"""An agent is known by one name, and the page cannot show it under any other."""
import json
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

import app
from test_unclear_tags import RoomTestCase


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


if __name__ == "__main__":
    unittest.main()
