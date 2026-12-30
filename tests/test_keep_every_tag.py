"""An agent is told about every tag: several at once, while it starts, and while it is renamed."""
import json
import re
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import agents
import app
import mcp_bridge
import wrapper
from agents import AgentTrigger, move_notes, take_notes
from test_unclear_tags import RoomTestCase


class NoteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.server = AgentTrigger(None, data_dir=tmp.name)
        self.queue = self.dir / "codex_queue.jsonl"

    def tag(self, channel="general", name="codex", **kwargs):
        self.server.trigger_sync(name, message="Ben: look", channel=channel, **kwargs)

    def prompts(self):
        return [text for text, _ in wrapper._prompts_for(take_notes(self.queue))]

    def test_one_channel_or_job_thread_is_named_in_one_tagged_line(self):
        self.tag("dev")
        self.tag("dev")
        self.assertEqual(self.prompts(), ["[agentchattr] mentioned in #dev"])
        self.tag(job_id=3)
        self.assertEqual(self.prompts(), ["[agentchattr] mentioned in job 3"])
        self.assertEqual(self.prompts(), [])

    def test_tags_in_several_places_are_all_named(self):
        self.tag("mining")
        self.tag("christmas")
        self.tag(job_id=3)
        self.assertEqual(self.prompts(), ["[agentchattr] mentioned in #mining, #christmas and job 3"])

    def test_written_prompts_are_always_tagged_and_do_not_replace_a_tag_or_each_other(self):
        tag = agents.NOTIFICATION_TAG
        self.tag("plans", prompt="Your turn")
        self.tag("dev")
        self.tag("news", prompt=f"{tag} mentioned in #ops")
        prompts = self.prompts()
        self.assertEqual([prompts[0], prompts[2]], [f"{tag} Your turn", f"{tag} {tag} mentioned in #ops"])
        self.assertIn("#dev", prompts[1])

    def test_nothing_is_lost_while_the_notes_are_being_read(self):
        total, got, stop = 400, [], threading.Event()

        def read():
            while not stop.is_set():
                got.extend(take_notes(self.queue))
            got.extend(take_notes(self.queue))

        with patch.object(agents.log, "info"):
            reader = threading.Thread(target=read)
            reader.start()
            for i in range(total):
                self.tag(f"c{i}")
            stop.set()
            reader.join(10)
        self.assertEqual([n["channel"] for n in got], [f"c{i}" for i in range(total)])

    def test_a_tag_survives_a_crash_while_reading(self):
        self.tag("dev")
        self.queue.rename(self.queue.with_suffix(".taken"))
        self.assertIn("#dev", self.prompts()[0])

    def test_old_notes_are_dropped(self):
        for age, prompt, raw, kept in ((1800, "", False, 1), (7200, "", False, 0), (300, "/clear", True, 0), (5, "/clear", True, 1)):
            note = {"channel": "dev", "prompt": prompt, "raw": raw, "at": time.time() - age}
            self.queue.write_text(json.dumps(note) + "\nnot json\n", "utf-8")
            self.assertEqual(len(take_notes(self.queue)), kept, note)

    def test_a_renamed_agent_keeps_its_notes(self):
        self.tag("dev")
        self.tag("news", name="codex-cam")
        new = self.dir / "codex-cam_queue.jsonl"
        move_notes(self.queue, new)
        self.assertEqual(sorted(n["channel"] for n in take_notes(new)), ["dev", "news"])
        move_notes(self.queue, new)  # nothing waiting is fine
        self.assertEqual(take_notes(new), [])

    def test_a_tag_sent_while_the_agent_starts_is_typed_once_it_is_up(self):
        self.tag("dev")
        typed, started = [], time.monotonic()
        done = threading.Event()

        def inject(text):
            typed.append((text, time.monotonic() - started))
            done.set()
            raise SystemExit  # ends the watcher thread

        with patch.object(wrapper, "_fetch_role", return_value=""), \
             patch.object(wrapper, "_fetch_active_rules", return_value=None):
            threading.Thread(target=wrapper._queue_watcher, args=(lambda: ("codex", self.queue), inject),
                             kwargs={"start_delay": 1}, daemon=True).start()
            self.assertTrue(done.wait(10))
        self.assertIn("#dev", typed[0][0])
        self.assertGreater(typed[0][1], 1)


class ConversionRequestTests(RoomTestCase):
    def setUp(self):
        super().setUp()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.queue = Path(tmp.name) / "claude_queue.jsonl"
        self.swap(app, "agents", AgentTrigger(app.registry, data_dir=tmp.name))
        app.registry.register("claude")
        self.client = self.post_client(("/api/trigger-agent", app.trigger_agent_silent))

    def test_a_conversion_request_names_its_message_and_the_tool_to_read_it(self):
        for i in range(30):
            app.store.add("Ben", f"message {i}", channel="dev")
        body = {"agent": "claude", "message": "x", "channel": "dev"}
        # A reader that has read the channel before has a cursor, which a falsy since_id falls back to.
        # Agent names need an authenticated session, so a person's name stands in; the read path is the same.
        mcp_bridge.chat_read(sender="Ben", channel="dev")
        for msg_id in (0, 1, 7):
            with self.subTest(source_msg_id=msg_id):
                self.client.post("/api/trigger-agent", json=body | {"source_msg_id": msg_id})
                prompts = [text for text, _ in wrapper._prompts_for(take_notes(self.queue))]
                self.assertEqual(len(prompts), 1)
                self.assertTrue(
                    prompts[0].startswith(f"{agents.NOTIFICATION_TAG} conversion request in #dev: "), prompts[0])
                self.assertIn("chat_propose_job", prompts[0])
                call = re.search(r"chat_read\(channel='dev', since_id=(-?\d+), limit=(\d+)\)", prompts[0])
                self.assertIsNotNone(call, prompts[0])
                text = mcp_bridge.chat_read(sender="Ben", channel="dev", since_id=int(call[1]), limit=int(call[2]))
                # A short read appends a note after the array; an empty one is a text hint instead.
                read = json.JSONDecoder().raw_decode(text)[0] if text.startswith("[") else []
                self.assertIn(msg_id, [m["id"] for m in read], f"{prompts[0]}\n{text}")
        for extra in ({}, {"source_msg_id": -1}, {"prompt": "do X"}):
            with self.subTest(**extra):
                response = self.client.post("/api/trigger-agent", json=body | extra)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(take_notes(self.queue), [])


if __name__ == "__main__":
    unittest.main()
