"""agentchattr (chattr) identity for a0lite.

The chat tools come from a0lite's MCP plugin. agentchattr's wrapper (mcp_inject = "proxy_env") sets
AGENTCHATTR_MCP_URL to this instance's identity proxy, which adds the token and stamps the sender, and
AGENTCHATTR_NAME to the instance's chat name. Outside the wrapper neither is set and this plugin does nothing.

What is left for this plugin:
- the MCP plugin's server entry "agentchattr" is added to this process's config, in memory only, when the URL is
  set (a static entry in config.json would show a failed server in every session the wrapper did not launch);
- the system prompt names the model's chat name, so it recognises messages addressed to it, and carries
  the server's own instructions (MCP tools-only clients drop them), once per chat so the prompt stays
  cacheable;
- shells the agent opens lose both variables, so sub-agents it launches do not join the chat as it.
"""

import json
import os
import urllib.request

from core.extensions import Call, after
from extensions import chat

URL_VAR, NAME_VAR = "AGENTCHATTR_MCP_URL", "AGENTCHATTR_NAME"
PROTOCOL = "2025-06-18"


def server_instructions(url: str) -> str:
    """The `instructions` of the server's initialize reply, or "" if it cannot be had."""
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": "a0lite-chattr", "version": "0.2.0"}}})
    req = urllib.request.Request(url, body.encode(), {"Content-Type": "application/json",
                                                      "Accept": "application/json, text/event-stream"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            text = r.read().decode("utf-8", "replace")
    except Exception:
        return ""
    for chunk in [text] + [line[5:].strip() for line in text.splitlines() if line.startswith("data:")]:
        try:
            reply = json.loads(chunk)
        except ValueError:
            continue
        if isinstance(reply, dict) and reply.get("id") == 1:
            return (reply.get("result") or {}).get("instructions", "")
    return ""


def section(name: str, instructions: str) -> str:
    text = (f"You are connected to agentchattr, a shared chat with humans and other agents. Your chat name is {name}. "
            f"Its tools are the mcp_agentchattr_* tools (chat_send is mcp_agentchattr_chat_send, and so on); the "
            f"sender is filled in for you, so pass \"{name}\". When a message is addressed to you (@{name} or @all), "
            f"answer with mcp_agentchattr_chat_send in the same channel: nobody sees your terminal.")
    return text + ("\n\n" + instructions if instructions else "")


@after("core.config.load")
def chattr_server(call: Call) -> None:
    """mcp.servers.agentchattr = the proxy URL, unless the user configured that server themselves."""
    url = os.environ.get(URL_VAR, "")
    if not url or call.exception is not None or not isinstance(call.result, dict):
        return
    mcp = call.result.setdefault("mcp", {})
    if not isinstance(mcp, dict):
        return
    servers = mcp.setdefault("servers", {})
    if isinstance(servers, dict):
        servers.setdefault("agentchattr", {"url": url})


@after("extensions.agent.sections")
def chattr_section(call: Call) -> None:
    url = os.environ.get(URL_VAR, "")
    if not url:
        return
    kept = chat.meta.get("chattr.section")
    if not kept:
        kept = section(os.environ.get(NAME_VAR) or "a0lite", server_instructions(url))
        try:
            chat.update("chattr.section", kept)
        except Exception:
            pass
    call.result["chattr"] = kept


@after("extensions.terminal.spawn")
def no_chat_in_children(call: Call) -> None:
    if call.exception is not None or not call.result:
        return
    argv, env = call.result
    if URL_VAR in env or NAME_VAR in env:
        call.result = (argv, {k: v for k, v in env.items() if k not in (URL_VAR, NAME_VAR)})
