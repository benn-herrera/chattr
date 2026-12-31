"""chattr identity plugin, with a0lite's MCP plugin and chattr's identity proxy in the path.

Checks:
- the plugin reads the variables chattr's wrapper sets for a0lite (CHATTR_MCP_URL / CHATTR_NAME);
- shells lose both variables (sub-agents stay off the chat);
- the prompt section names the chat name and carries the server's instructions, and is absent outside the wrapper;
- the MCP plugin sees the chattr server only when the URL variable is set (in-memory config entry);
- end to end: MCP plugin client -> chattr identity proxy -> server; the proxy adds the token and stamps the sender,
  and the prompt section names only tools the MCP plugin registered.

Run: just test-a0lite
(it sets A0LITE_SRC, MCP_PLUGIN, CHATTR_SRC and the PYTHONPATH this suite imports through.)
"""

import asyncio
import importlib.util
import json
import os
import re
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

missing = [var for var in ("A0LITE_SRC", "MCP_PLUGIN", "CHATTR_SRC") if not os.environ.get(var)]
if missing:
    sys.exit(f"{', '.join(missing)} not set: run this suite with `just test-a0lite`")
MCP_PLUGIN = Path(os.environ["MCP_PLUGIN"])
CHATTR_SRC = Path(os.environ["CHATTR_SRC"])

import chattr  # noqa: E402
import config_loader  # noqa: E402
from agents import MCP_SERVER_NAME  # noqa: E402
from core import config, extensions  # noqa: E402
from extensions import terminal  # noqa: E402
from mcp_proxy import McpIdentityProxy  # noqa: E402

INSTRUCTIONS = "chattr: be kind."
seen: list[dict] = []


class Upstream(BaseHTTPRequestHandler):
    """A tiny streamable-HTTP MCP server: initialize, tools/list, tools/call (echoes what it got)."""
    sse = False

    def log_message(self, *a):
        pass

    def do_POST(self):
        msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "id" not in msg:
            self.send_response(202); self.end_headers(); return
        method = msg["method"]
        if method == "initialize":
            result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "fake"},
                      "instructions": INSTRUCTIONS}
        elif method == "tools/list":
            result = {"tools": [{"name": "chat_send", "description": "send", "inputSchema": {
                "type": "object", "properties": {"sender": {"type": "string"}, "message": {"type": "string"}},
                "required": ["sender", "message"]}}]}
        else:
            seen.append({"args": msg["params"]["arguments"], "auth": self.headers.get("Authorization", "")})
            result = {"content": [{"type": "text", "text": "Sent (id=1)"}]}
        body = json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result})
        self.send_response(200)
        self.send_header("Mcp-Session-Id", "s1")
        if Upstream.sse:
            body = f"event: message\ndata: {body}\n\n"
            self.send_header("Content-Type", "text/event-stream")
        else:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body.encode())))
        self.end_headers()
        self.wfile.write(body.encode())


def serve():
    server = HTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class FakeCall:
    def __init__(self, result):
        self.result, self.exception = result, None


def load_mcp_plugin():
    spec = importlib.util.spec_from_file_location("a0_mcp_ext", MCP_PLUGIN / "extensions" / "mcp.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_names_match_wrapper():
    a0lite = config_loader.load_config(CHATTR_SRC)["agents"]["a0lite"]
    wrapper = (a0lite["mcp_env_var"], a0lite["mcp_name_env_var"])
    plugin = (chattr.URL_VAR, chattr.NAME_VAR)
    assert plugin == wrapper, f"plugin reads {plugin}, wrapper sets {wrapper}"
    print("ok plugin reads the variables the wrapper sets")


def test_spawn_strips():
    os.environ.update({chattr.URL_VAR: "http://127.0.0.1:1/mcp", chattr.NAME_VAR: "a0lite-2"})
    try:
        argv, env = terminal.spawn("[t:")
    finally:
        os.environ.pop(chattr.URL_VAR); os.environ.pop(chattr.NAME_VAR)
    assert chattr.URL_VAR not in env and chattr.NAME_VAR not in env, "chat vars leaked into the shell"
    assert env.get("PS1", "").startswith("[t:") and "PATH" in env, "other env lost"
    print("ok spawn strips chat vars")


def test_section(url):
    chattr.chat.meta.pop("chattr.section", None)
    call = FakeCall({})
    chattr.chattr_section(call)
    assert "chattr" not in call.result, "section outside the wrapper"
    for sse in (False, True):
        Upstream.sse = sse
        chattr.chat.meta.pop("chattr.section", None)
        os.environ.update({chattr.URL_VAR: url, chattr.NAME_VAR: "a0lite-2"})
        try:
            call = FakeCall({})
            chattr.chattr_section(call)
        finally:
            os.environ.pop(chattr.URL_VAR); os.environ.pop(chattr.NAME_VAR)
        text = call.result["chattr"]
        assert "a0lite-2" in text and INSTRUCTIONS in text, text
    Upstream.sse = False
    print("ok section: name + server instructions (json and sse), none outside the wrapper")


def test_section_kept_only_with_instructions(url):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        dead = f"http://127.0.0.1:{s.getsockname()[1]}/mcp"
    chattr.chat.meta.pop("chattr.section", None)
    os.environ[chattr.NAME_VAR] = "a0lite-2"
    try:
        os.environ[chattr.URL_VAR] = dead
        call = FakeCall({})
        chattr.chattr_section(call)
        text = call.result["chattr"]
        assert "a0lite-2" in text and INSTRUCTIONS not in text, text
        assert "chattr.section" not in chattr.chat.meta, "kept a section built without the instructions"

        os.environ[chattr.URL_VAR] = url
        call = FakeCall({})
        chattr.chattr_section(call)
        assert INSTRUCTIONS in call.result["chattr"], call.result["chattr"]
        assert INSTRUCTIONS in chattr.chat.meta.get("chattr.section", ""), "section with the instructions not kept"

        os.environ[chattr.URL_VAR] = dead
        call = FakeCall({})
        chattr.chattr_section(call)
        assert INSTRUCTIONS in call.result["chattr"], "kept section not served"
    finally:
        os.environ.pop(chattr.URL_VAR, None); os.environ.pop(chattr.NAME_VAR, None)
        chattr.chat.meta.pop("chattr.section", None)
    print("ok section kept only once it carries the server's instructions")


def test_specs(mcp):
    os.environ.pop(chattr.URL_VAR, None)
    assert mcp.specs() == {}, mcp.specs()
    os.environ[chattr.URL_VAR] = "http://127.0.0.1:9/mcp"
    try:
        assert mcp.specs() == {MCP_SERVER_NAME: {"url": "http://127.0.0.1:9/mcp", "headers": {}}}, mcp.specs()
        config.settings = {"mcp": {"servers": {MCP_SERVER_NAME: {"url": "http://mine/mcp"}}}}
        assert mcp.specs()[MCP_SERVER_NAME]["url"] == "http://mine/mcp", "user's own entry overridden"
    finally:
        os.environ.pop(chattr.URL_VAR, None)
        config.settings = {}
    assert config.load() == {}, "the in-memory entry leaked into the config"
    print("ok MCP plugin sees the chattr server only with the URL variable; a user entry wins")


def test_through_proxy(mcp, port):
    proxy = McpIdentityProxy(upstream_base=f"http://127.0.0.1:{port}", upstream_path="/mcp",
                             agent_name="a0lite-2", instance_token="tok123")
    assert proxy.start() is not False
    try:
        os.environ[chattr.URL_VAR] = f"{proxy.url}/mcp"
        try:
            async def go():
                await mcp.ensure()
                assert not mcp.errors, mcp.errors
                named = re.findall(r"\bmcp_\w+\b(?!\*)", chattr.section("a0lite-2", ""))
                assert f"mcp_{MCP_SERVER_NAME}_chat_send" in named, named
                assert all(name in mcp.cache for name in named), (named, sorted(mcp.cache))
                tool = mcp.cache[f"mcp_{MCP_SERVER_NAME}_chat_send"]
                result = await tool.run(sender="someone-else", message="hi")
                await mcp._drop(MCP_SERVER_NAME)
                return result
            result = asyncio.run(go())
        finally:
            os.environ.pop(chattr.URL_VAR, None)
    finally:
        proxy.stop()
    assert "Sent" in result.text, result.text
    assert seen[-1]["args"]["sender"] == "a0lite-2", seen[-1]
    assert seen[-1]["auth"] == "Bearer tok123", seen[-1]
    print("ok end to end: proxy adds the token and stamps the sender; the section names only registered tools")


def main():
    server = serve()
    url = f"http://127.0.0.1:{server.server_port}/mcp"
    test_names_match_wrapper()
    test_spawn_strips()
    test_section(url)
    test_section_kept_only_with_instructions(url)
    config.layers, config.settings = {}, {}  # no config files: only what the hook adds
    mcp = load_mcp_plugin()
    test_specs(mcp)
    test_through_proxy(mcp, server.server_port)
    print("ALL OK")


if __name__ == "__main__":
    main()
