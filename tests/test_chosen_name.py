"""An agent is known by one name, and the page cannot show it under any other."""
import contextlib
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient

import app
import config_loader
import mcp_bridge
import wrapper
from registry import RuntimeRegistry
from store import MessageStore
from test_identity_contract import auth_ctx
from test_unclear_tags import RoomTestCase

ROOT = Path(__file__).resolve().parents[1]


class PageRenameTests(RoomTestCase):
    """Renames sent from the page over its real WebSocket endpoint."""

    def setUp(self):
        super().setUp()
        self.api = FastAPI()
        self.api.add_api_websocket_route("/ws", app.websocket_endpoint)
        self.swap(app, "session_token", "t")
        app.agents.get_status.return_value = {}
        app.registry.register("claude")

    def frames_after(self, event):
        """Sends `event`, then a probe the endpoint refuses, and returns every frame up to that refusal."""
        with TestClient(self.api).websocket_connect("/ws?token=t") as ws:
            ws.send_text(json.dumps(event))
            ws.send_text(json.dumps({"type": "rule_activate", "id": 999999}))
            frames = []
            while not frames or frames[-1].get("type") != "rule_error":
                frames.append(json.loads(ws.receive_text()))
        return frames

    def test_a_refused_rename_changes_nothing_and_says_why(self):
        before = app.registry.get_agent_config()
        frames = self.frames_after({"type": "rename_agent", "name": "claude", "label": "codex"})
        errors = [f for f in frames if f.get("type") == "rename_error"]
        self.assertEqual(len(errors), 1, frames)
        self.assertTrue(errors[0].get("error"))
        self.assertEqual(app.registry.get_agent_config(), before)

    def test_a_renames_label_is_the_new_name(self):
        self.frames_after({"type": "rename_agent", "name": "claude", "label": "Claude Music"})
        config = app.registry.get_agent_config()
        self.assertEqual(list(config), ["claude-music"])
        self.assertEqual(config["claude-music"]["label"], "claude-music")

    def test_the_pages_family_labels_are_the_registrys(self):
        with TestClient(self.api).websocket_connect("/ws?token=t") as ws:
            frame = json.loads(ws.receive_text())
            while frame.get("type") != "base_colors":
                frame = json.loads(ws.receive_text())
        labels = {base: entry["label"] for base, entry in frame["data"].items()}
        self.assertEqual(labels["claude"], app.registry.get_agent_config()["claude"]["label"])
        self.assertEqual(labels, {base: app.registry.family_label(base)
                                  for base in ("claude", "codex")})


class RegisterRouteTests(RoomTestCase):
    """Chosen names through the real register and heartbeat routes."""

    def setUp(self):
        super().setUp()
        self.client = self.post_client(("/api/register", app.register_agent),
                                       ("/api/heartbeat/{agent_name}", app.heartbeat))

    def register(self, name):
        return self.client.post("/api/register", json={"base": "claude", "name": name}).json()

    def test_a_chosen_name_is_the_agents_name_everywhere(self):
        agent = self.register("claude-chattr")
        self.assertEqual(agent["name"], "claude-chattr")
        mcp_bridge.chat_send(sender="claude", message="hello", channel="dev", ctx=auth_ctx(agent["token"]))
        self.assertEqual([m["sender"] for m in app.store.get_recent(50) if m["text"] == "hello"],
                         ["claude-chattr"])
        self.assertEqual(self.woken_by("@claude-chattr hi"), ["claude-chattr"])
        self.assertEqual(list(app.registry.get_agent_config()), ["claude-chattr"])

    def test_a_malformed_register_body_answers_400(self):
        before = app.registry.get_agent_config()
        answer = self.client.post("/api/register", json={"base": "claude", "name": 5})
        self.assertEqual(answer.status_code, 400)
        self.assertTrue(answer.json().get("error"))
        self.assertEqual(app.registry.get_agent_config(), before)

    def test_a_stale_rename_entry_cannot_move_a_chosen_name(self):
        self.register("claude-chattr")
        app.registry.rename("claude-chattr", "claude-x")
        agent = self.register("claude-chattr")
        beat = self.client.post("/api/heartbeat/claude-chattr",
                                headers={"Authorization": f"Bearer {agent['token']}"})
        self.assertEqual(beat.json().get("name"), "claude-chattr")

    def test_a_chosen_name_stays_protected_while_its_agent_sleeps_and_after_it_leaves(self):
        for reclaimable in (True, False):
            with self.subTest(reclaimable=reclaimable):
                app.registry.register("claude", name="reviewer")
                app.registry.deregister("reviewer", reclaimable=reclaimable)
                answer = mcp_bridge.chat_send(sender="reviewer", message="impostor", channel="dev")
                self.assertTrue(answer.startswith("Error"), answer)
                self.assertEqual([m for m in app.store.get_recent(50) if m["sender"] == "reviewer"], [])
                self.assertEqual(self.client.post("/api/heartbeat/reviewer").status_code, 403)


class WrapperChosenNameTests(unittest.TestCase):
    """The delivered wrapper scripts, run as a person runs them, against the real register route.

    Safe only because wrapper.py exits at its "not found on PATH" check before
    run_agent, which runs `tmux kill-session` on the user's default tmux server.
    """

    @classmethod
    def setUpClass(cls):
        cls.agents = config_loader.load_config(ROOT).get("agents", {})

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        registry = RuntimeRegistry(data_dir=str(self.tmp))
        registry.seed(self.agents)
        for target, name, value in (
            (app, "registry", registry), (app, "store", MessageStore(str(self.tmp / "messages.jsonl"))),
            (app, "_event_loop", None),
            (mcp_bridge, "_presence", {}), (mcp_bridge, "_activity", {}), (mcp_bridge, "_cursors", {}),
        ):
            patcher = patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.port = self.serve()

    def serve(self):
        api = FastAPI()
        api.add_api_route("/api/register", app.register_agent, methods=["POST"])
        api.add_api_route("/api/heartbeat/{agent_name}", app.heartbeat, methods=["POST"])
        api.add_api_route("/api/deregister/{name}", app.deregister_agent, methods=["POST"])
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        self.addCleanup(sock.close)
        server = uvicorn.Server(uvicorn.Config(api, log_level="warning", access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(5)
        self.addCleanup(stop)
        deadline = time.monotonic() + 5
        while not server.started:
            if time.monotonic() > deadline:
                self.fail("test server did not start")
            time.sleep(0.01)
        return sock.getsockname()[1]

    def command(self, script, *args):
        dirs = {}
        for key in ("PATH", "HOME", "AGENTCHATTR_AGENT_CWD", "data"):
            dirs[key] = self.tmp / f"run-{key.lower()}"
            dirs[key].mkdir(exist_ok=True)
        env = {key: str(dirs[key]) for key in ("PATH", "HOME", "AGENTCHATTR_AGENT_CWD")}
        env["PYTHONUNBUFFERED"] = "1"
        argv = [sys.executable, str(ROOT / script), *args,
                "--port", str(self.port), "--data-dir", str(dirs["data"])]
        return argv, env

    def run_script(self, script, *args, timeout=20):
        argv, env = self.command(script, *args)
        try:
            return subprocess.run(argv, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                                  text=True, encoding="utf-8", timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            self.fail(f"{script} still running after {timeout}s: {exc.stdout!r} {exc.stderr!r}")

    def require_cli(self):
        command = self.agents.get("claude", {}).get("command", "")
        if not command or os.sep in command or "/" in command:
            self.skipTest("agents.claude.command is not a bare command name")

    def api_agent(self):
        for name, cfg in self.agents.items():
            if cfg.get("type") == "api" and cfg.get("base_url"):
                return name
        self.skipTest("no API agent with a base_url in the config")

    def test_the_wrapper_registers_under_its_chosen_name(self):
        self.require_cli()
        for attempt in (1, 2):
            with self.subTest(run=attempt):
                run = self.run_script("wrapper.py", "claude", "--name", "claude-chattr")
                self.assertIn("Registered as: claude-chattr", run.stdout + run.stderr)
                self.assertEqual(app.registry.get_all_names(), [])
                # claim answers an error string only when no live or reclaimable identity holds the name.
                self.assertIsInstance(app.registry.claim("claude-chattr"), str)

    def test_a_refused_chosen_name_stops_the_wrapper_with_no_fallback(self):
        for script, base in (("wrapper.py", "claude"), ("wrapper_api.py", None)):
            with self.subTest(script=script):
                if base is None:
                    base = self.api_agent()
                else:
                    self.require_cli()
                name = f"{base}-chattr"
                held = app.registry.register(base, name=name)
                before = app.registry.get_all_names()
                run = self.run_script(script, base, "--name", name)
                self.assertEqual(app.registry.get_all_names(), before)
                self.assertEqual((app.registry.resolve_token(held["token"]) or {}).get("name"), name)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(name, run.stdout + run.stderr)

    def test_a_refused_reregistration_is_retried_under_the_chosen_name_and_reported_once(self):
        reregister = wrapper._reregistration(self.port, "claude", "claude-chattr")
        app.registry.register("claude", name="claude-chattr")
        refusal = app.registry.register("claude", name="claude-chattr")
        self.assertIsInstance(refusal, str)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertIsNone(reregister())
            self.assertIsNone(reregister())
            self.assertEqual(output.getvalue().count(refusal), 1, output.getvalue())

            app.registry.deregister("claude-chattr")
            registration = reregister()
            self.assertEqual(app.registry.resolve_token(registration["token"])["name"], "claude-chattr")

            app.registry.deregister("claude-chattr")
            app.registry.register("claude", name="claude-chattr")
            self.assertIsNone(reregister())
        self.assertEqual(output.getvalue().count(refusal), 2, output.getvalue())


if __name__ == "__main__":
    unittest.main()
