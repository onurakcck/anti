import hashlib
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import ai_opera_parallel as runner


def task(ident, owned):
    return {"id": ident, "prompt": f"Create {owned}", "owns": [owned], "deps": []}


class ParallelTest(unittest.TestCase):
    def test_second_runner_cannot_take_same_lock(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, "DATA", Path(tmp)):
            with runner.run_lock():
                with self.assertRaisesRegex(RuntimeError, "Another ai-opera run"):
                    with runner.run_lock():
                        pass

    def test_opus_plan_validated_before_use(self):
        plan = {"tasks": [task("a", "site/a.md"), task("b", "site/b.md")]}
        cfg = {"roles": {"opus": {"argv": ["claude", "-p"]}}}
        reply = SimpleNamespace(returncode=0, stdout=json.dumps({"result": json.dumps(plan)}), stderr="")
        with patch.object(runner.shutil, "which", return_value="claude"), \
             patch.object(runner.subprocess, "run", return_value=reply) as call:
            manifest = runner.plan_goal("Review site", cfg)
        self.assertEqual(len(manifest["tasks"]), 2)
        self.assertEqual(manifest["goal"], "Review site")
        self.assertIn("sole ai-opera planner", call.call_args.args[0][-1])

    def test_rejects_conflicting_ownership_and_cycles(self):
        with self.assertRaisesRegex(ValueError, "Two tasks own"):
            runner.validate({"tasks": [task("a", "site/x.md"), task("b", "site/x.md")]})
        with self.assertRaisesRegex(ValueError, "Two tasks own"):
            runner.validate({"tasks": [task("a", "site/A.md"), task("b", "site/a.md")]})
        with self.assertRaisesRegex(ValueError, "Windows reserved"):
            runner.validate({"tasks": [task("a", "site/CON.md")]})
        a, b = task("a", "site/a.md"), task("b", "site/b.md")
        a["deps"], b["deps"] = ["b"], ["a"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            runner.validate({"tasks": [a, b]})
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            runner.validate({"tasks": [task("a", "site/../outside.md")]})

    def test_two_workers_overlap_and_commit_only_owned_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / ".ai-opera-parallel"
            cfg = root / "ai-opera.config.json"
            cfg.write_text(json.dumps({"roles": {"worker": {}}}))
            manifest = {"tasks": [task("a", "site/a.md"), task("b", "site/b.md")]}
            data.mkdir()
            (data / "state.json").write_text(json.dumps({"manifest": manifest, "status": "ready",
                "tasks": {"a": {"status": "pending", "attempts": 0},
                          "b": {"status": "pending", "attempts": 0}}}))
            barrier = threading.Barrier(2, timeout=2)

            def fake_invoke(item, config, attempt):
                ident = item["id"]
                stage = data / f"stage-{ident}"
                target = stage / "site" / f"{ident}.md"
                target.parent.mkdir(parents=True)
                target.write_text(ident)
                barrier.wait()  # A serial implementation would fail this test.
                return {"stage": str(stage), "changed": [f"site/{ident}.md"],
                        "hashes": {f"site/{ident}.md": hashlib.sha256(ident.encode()).hexdigest()},
                        "result": "done"}

            with patch.object(runner, "ROOT", root), patch.object(runner, "DATA", data), \
                 patch.object(runner, "STATE", data / "state.json"), \
                 patch.object(runner, "LOG", data / "events.jsonl"), \
                 patch.object(runner, "CONFIG", cfg), \
                 patch.object(runner, "preflight", return_value=[]), \
                 patch.object(runner, "invoke", side_effect=fake_invoke):
                self.assertEqual(runner.run(), 0)
                self.assertEqual((root / "site/a.md").read_text(), "a")
                self.assertEqual((root / "site/b.md").read_text(), "b")

    def test_prepared_commit_is_repeatable_but_rejects_other_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "stage/site/a.md"
            target = root / "site/a.md"
            source.parent.mkdir(parents=True)
            target.parent.mkdir()
            source.write_text("new")
            target.write_text("old")
            digest = lambda value: hashlib.sha256(value.encode()).hexdigest()
            prepared = {"stage": str(source.parent.parent),
                        "hashes": {"site/a.md": digest("new")},
                        "baseline": {"site/a.md": digest("old")}, "result": "ok"}
            with patch.object(runner, "ROOT", root):
                runner.commit_prepared({"prepared": prepared})
                self.assertEqual(target.read_text(), "new")
                runner.commit_prepared({"prepared": prepared})
                target.write_text("user edit")
                with self.assertRaisesRegex(RuntimeError, "changed while worker"):
                    runner.commit_prepared({"prepared": prepared})

    def test_restart_finishes_prepared_output_without_model_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / ".ai-opera-parallel"
            data.mkdir()
            stage = data / "stage-a"
            staged = stage / "site/a.md"
            staged.parent.mkdir(parents=True)
            staged.write_text("ready")
            digest = hashlib.sha256(b"ready").hexdigest()
            prepared = {"stage": str(stage), "hashes": {"site/a.md": digest},
                        "baseline": {"site/a.md": None}, "result": "ready"}
            state = {"manifest": {"tasks": [task("a", "site/a.md")]},
                     "tasks": {"a": {"status": "prepared", "attempts": 1,
                                     "prepared": prepared}}}
            (data / "state.json").write_text(json.dumps(state))
            (root / "ai-opera.config.json").write_text("{}")
            with patch.object(runner, "ROOT", root), patch.object(runner, "DATA", data), \
                 patch.object(runner, "STATE", data / "state.json"), \
                 patch.object(runner, "LOG", data / "events.jsonl"), \
                 patch.object(runner, "CONFIG", root / "ai-opera.config.json"), \
                 patch.object(runner, "preflight") as preflight, \
                 patch.object(runner, "invoke") as invoke:
                self.assertEqual(runner.run(), 0)
                self.assertEqual((root / "site/a.md").read_text(), "ready")
                preflight.assert_not_called()
                invoke.assert_not_called()

    def test_restart_blocks_conflicting_prepared_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / ".ai-opera-parallel"
            stage_file = data / "stage-a/site/a.md"
            target = root / "site/a.md"
            stage_file.parent.mkdir(parents=True)
            target.parent.mkdir()
            stage_file.write_text("worker")
            target.write_text("user edit")
            prepared = {"stage": str(stage_file.parent.parent),
                        "hashes": {"site/a.md": hashlib.sha256(b"worker").hexdigest()},
                        "baseline": {"site/a.md": hashlib.sha256(b"old").hexdigest()},
                        "result": "worker"}
            state = {"manifest": {"tasks": [task("a", "site/a.md")]},
                     "tasks": {"a": {"status": "prepared", "attempts": 1,
                                     "prepared": prepared}}}
            (data / "state.json").write_text(json.dumps(state))
            (root / "ai-opera.config.json").write_text("{}")
            with patch.object(runner, "ROOT", root), patch.object(runner, "DATA", data), \
                 patch.object(runner, "STATE", data / "state.json"), \
                 patch.object(runner, "LOG", data / "events.jsonl"), \
                 patch.object(runner, "CONFIG", root / "ai-opera.config.json"), \
                 patch.object(runner, "preflight") as preflight:
                self.assertEqual(runner.run(), 2)
                self.assertEqual(target.read_text(), "user edit")
                self.assertEqual(json.loads((data / "state.json").read_text())["tasks"]["a"]["status"], "blocked")
                preflight.assert_not_called()


if __name__ == "__main__":
    unittest.main()
