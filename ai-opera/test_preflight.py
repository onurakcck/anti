import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ai_opera as app


class PreflightTest(unittest.TestCase):
    def test_blocked_host_does_not_consume_an_attempt(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            state = root / "state.json"
            cfg = root / "config.json"
            cfg.write_text(json.dumps({"roles": {"worker": {"driver": "codex", "argv": ["codex"]}}}))
            state.write_text(json.dumps({"version": 1, "stage": "worker", "attempts": 0,
                                         "calls_total": 0, "order": "test"}))
            with patch.object(app, "STATE", state), patch.object(app, "CONFIG", cfg), \
                 patch.object(app, "preflight", return_value=["blocked"]), \
                 patch.object(app, "call_model") as call:
                self.assertEqual(app.run(1), 2)
                self.assertEqual(app.load_state()["calls_total"], 0)
                call.assert_not_called()

    def test_file_worker_prompt_requires_written_artifacts(self):
        prompt = app.prompt_for({"stage": "worker", "file_task": True,
                                 "order": "Write site/index.html"})
        self.assertIn("Create the requested files", prompt)
        self.assertIn("Write site/index.html", prompt)


if __name__ == "__main__":
    unittest.main()
