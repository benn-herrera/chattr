"""chattr identity plugin, with a0lite's MCP plugin and agentchattr's identity proxy in the path.

Checks:
- shells lose AGENTCHATTR_MCP_URL / AGENTCHATTR_NAME (sub-agents stay off the chat);
- the prompt section names the chat name and carries the server's instructions, and is absent outside the wrapper;
- the MCP plugin sees an agentchattr server only when the URL variable is set (in-memory config entry);
- end to end: MCP plugin client -> agentchattr identity proxy -> server; the proxy adds the token and stamps the sender.

Run: ~/.a0lite/app/.venv/bin/python plugin/chattr/tests/test_chattr.py
(A0LITE_SRC, MCP_PLUGIN and AGENTCHATTR override where a0lite, the MCP plugin and agentchattr live.)
"""

import asyncio
import importlib.util
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SRC = Path(os.environ.get("A0LITE_SRC", Path.home() / ".a0lite" / "app")).expanduser()
MCP_PLUGIN = Path(os.environ.get("MCP_PLUGIN", Path.home() / ".a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin")).expanduser()
AGENTCHATTR = Path(os.environ.get("AGENTCHATTR", HERE.parents[2] / "agentchattr")).expanduser()
sys.path[:0] = [str(SRC / "a0lite"), str(HERE / "chattr" / "extensions")]

import chattr  # noqa: E402
from core import config, extensions  # noqa: E402
from extensions import terminal  # noqa: E402

INSTRUCTIONS = "agentchattr: be kind."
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
        assert "Your chat name is a0lite-2" in text and INSTRUCTIONS in text, text
    Upstream.sse = False
    print("ok section: name + server instructions (json and sse), none outside the wrapper")


def test_specs(mcp):
    os.environ.pop(chattr.URL_VAR, None)
    assert mcp.specs() == {}, mcp.specs()
    os.environ[chattr.URL_VAR] = "http://127.0.0.1:9/mcp"
    try:
        assert mcp.specs() == {"agentchattr": {"url": "http://127.0.0.1:9/mcp", "headers": {}}}, mcp.specs()
        config.settings = {"mcp": {"servers": {"agentchattr": {"url": "http://mine/mcp"}}}}
        assert mcp.specs()["agentchattr"]["url"] == "http://mine/mcp", "user's own entry overridden"
    finally:
        os.environ.pop(chattr.URL_VAR, None)
        config.settings = {}
    assert config.load() == {}, "the in-memory entry leaked into the config"
    print("ok MCP plugin sees agentchattr only with the URL variable; a user entry wins")


def test_through_proxy(mcp, port):
    sys.path.insert(0, str(AGENTCHATTR))
    from mcp_proxy import McpIdentityProxy
    proxy = McpIdentityProxy(upstream_base=f"http://127.0.0.1:{port}", upstream_path="/mcp",
                             agent_name="a0lite-2", instance_token="tok123")
    assert proxy.start() is not False
    try:
        os.environ[chattr.URL_VAR] = f"{proxy.url}/mcp"
        try:
            async def go():
                await mcp.ensure()
                assert not mcp.errors, mcp.errors
                tool = mcp.cache["mcp_agentchattr_chat_send"]
                result = await tool.run(sender="someone-else", message="hi")
                await mcp._drop("agentchattr")
                return result
            result = asyncio.run(go())
        finally:
            os.environ.pop(chattr.URL_VAR, None)
    finally:
        proxy.stop()
    assert "Sent" in result.text, result.text
    assert seen[-1]["args"]["sender"] == "a0lite-2", seen[-1]
    assert seen[-1]["auth"] == "Bearer tok123", seen[-1]
    print("ok end to end: proxy adds the token and stamps the sender")


def main():
    server = serve()
    url = f"http://127.0.0.1:{server.server_port}/mcp"
    test_spawn_strips()
    test_section(url)
    config.layers, config.settings = {}, {}  # no config files: only what the hook adds
    mcp = load_mcp_plugin()
    test_specs(mcp)
    test_through_proxy(mcp, server.server_port)
    print("ALL OK")


if __name__ == "__main__":
    main()
