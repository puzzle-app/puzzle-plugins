"""Tests for the puzzle-runs hooks. Standard library only.

Run from the repo root:  python3 -m unittest discover -s puzzle-runs/tests -v

Each test runs the hook script the way Claude Code does (JSON on stdin, the mode as
the first argument) against a throwaway state folder and project folder.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks", "puzzle_runs.py")
LOG = "mcp__puzzle__log_run_event"


class HookTest(unittest.TestCase):
    def setUp(self):
        self.data_dir = tempfile.mkdtemp()
        self.project = tempfile.mkdtemp()
        self.session = "test-session"

    def tearDown(self):
        shutil.rmtree(self.data_dir, ignore_errors=True)
        shutil.rmtree(self.project, ignore_errors=True)

    def config(self, **values):
        os.makedirs(os.path.join(self.project, ".claude"), exist_ok=True)
        with open(os.path.join(self.project, ".claude", "puzzle-runs.json"), "w") as f:
            json.dump(values, f)

    def run_hook(self, mode, payload):
        payload = dict(payload, session_id=self.session, cwd=self.project)
        env = dict(os.environ, CLAUDE_PLUGIN_DATA=self.data_dir, CLAUDE_PROJECT_DIR=self.project)
        result = subprocess.run(
            [sys.executable, HOOK, mode], input=json.dumps(payload),
            capture_output=True, text=True, env=env, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout.strip()
        return json.loads(out) if out else None

    def tool(self, name, tool_input=None, response=None):
        return self.run_hook("post-tool", {
            "tool_name": name,
            "tool_input": tool_input or {},
            "tool_response": response if response is not None else {"ok": True},
        })

    def stop(self, active=False, last_message=None):
        payload = {"stop_hook_active": active}
        if last_message is not None:
            payload["last_assistant_message"] = last_message
        return self.run_hook("stop", payload)

    # 1. Work with no log fires the reminder once.
    def test_work_without_log_reminds_once(self):
        self.tool("Edit", {"file_path": "/x/notes.md"})
        self.tool("mcp__intercom__update_article", {"id": 1})
        first = self.stop()
        self.assertIsNotNone(first)
        self.assertEqual(first["decision"], "block")
        reason = first["reason"]
        self.assertIn("never called `log_run_event`", reason)
        self.assertIn("`Edit`", reason)
        self.assertIn("`mcp__intercom__update_article`", reason)
        self.assertIn("No Puzzle step matches:", reason)
        self.assertIn("Not process work:", reason)
        self.assertIn("shown once", reason)
        # Never twice, even on a later turn of the same session.
        self.assertIsNone(self.stop())
        self.tool("Write", {"file_path": "/x/other.md"})
        self.assertIsNone(self.stop())

    # 2. Work with a log stays silent.
    def test_work_with_log_is_silent(self):
        self.tool("Write", {"file_path": "/x/a.md"})
        self.tool(LOG, {"events": [{"ref": "article:intercom:1", "step_id": 5,
                                     "status": "success", "final": True}]})
        self.assertIsNone(self.stop())

    # 3. A read-only session stays silent.
    def test_read_only_session_is_silent(self):
        for name in ("Read", "Grep", "Bash", "mcp__puzzle__list_steps",
                     "mcp__intercom__search_articles", "mcp__ccd_turn__update_plan",
                     "mcp__ccd_session__mark_chapter"):
            self.tool(name)
        self.assertIsNone(self.stop())

    # 4. stop_hook_active is respected.
    def test_stop_hook_active_is_respected(self):
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.assertIsNone(self.stop(active=True))
        self.config(enforce=True)
        self.assertIsNone(self.stop(active=True))

    # 5. enforce blocks instead of reminding once.
    def test_enforce_holds_every_stop_until_accounted_for(self):
        self.config(enforce=True)
        self.tool("Edit", {"file_path": "/x/a.md"})
        first = self.stop()
        self.assertEqual(first["decision"], "block")
        self.assertIn("enforced for this project", first["reason"])
        self.assertIn("you will be asked again", first["reason"])
        # The agent answers without logging or accounting for it: still held next stop.
        self.assertIsNone(self.stop(active=True, last_message="Done, the file is updated."))
        again = self.stop()
        self.assertEqual(again["decision"], "block")
        # The agent says no step matches: released.
        self.assertIsNone(self.stop(active=True, last_message="No Puzzle step matches: help-video swap."))
        self.assertIsNone(self.stop())

    def test_enforce_released_by_a_log(self):
        self.config(enforce=True)
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.assertEqual(self.stop()["decision"], "block")
        self.tool(LOG, {"events": [{"ref": "a:b:c", "step_id": 1, "status": "success", "final": True}]})
        self.assertIsNone(self.stop())

    def test_enforce_off_by_default_and_when_false(self):
        self.config(enforce=False)
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.assertIn("shown once", self.stop()["reason"])
        self.assertIsNone(self.stop())

    # 6. The existing open-run reminder still works.
    def test_open_run_reminder_still_works(self):
        self.tool(LOG, {"events": [{"ref": "deal:hubspot:42", "label": "Acme renewal",
                                     "step_id": 9, "status": "success"}]})
        first = self.stop()
        self.assertEqual(first["decision"], "block")
        self.assertIn("`deal:hubspot:42` (Acme renewal)", first["reason"])
        self.assertIn("no final event", first["reason"])
        self.assertNotIn("never called `log_run_event`", first["reason"])
        self.assertIsNone(self.stop())
        # Closing the run and opening another reminds about the new one only.
        self.tool(LOG, {"events": [{"ref": "deal:hubspot:42", "step_id": 9,
                                     "status": "success", "final": True}]})
        self.tool(LOG, {"events": [{"ref": "deal:hubspot:43", "step_id": 9, "status": "success"}]})
        second = self.stop()
        self.assertIn("deal:hubspot:43", second["reason"])
        self.assertNotIn("deal:hubspot:42", second["reason"])

    def test_failed_log_call_does_not_count_as_logged(self):
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.tool(LOG, {"events": [{"ref": "a:b:c", "step_id": 1, "status": "success"}]},
                  response={"isError": True})
        self.assertIn("never called `log_run_event`", self.stop()["reason"])

    def test_disabled_project_is_silent(self):
        self.config(enabled=False)
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.assertIsNone(self.stop())

    def test_last_message_read_from_transcript(self):
        self.config(enforce=True)
        self.tool("Edit", {"file_path": "/x/a.md"})
        self.stop()
        transcript = os.path.join(self.project, "t.jsonl")
        with open(transcript, "w") as f:
            f.write(json.dumps({"type": "user", "message": {"content": "hi"}}) + "\n")
            f.write(json.dumps({"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Not process work: edited a draft only."}]}}) + "\n")
        self.run_hook("stop", {"stop_hook_active": True, "transcript_path": transcript})
        self.assertIsNone(self.stop())


if __name__ == "__main__":
    unittest.main()
