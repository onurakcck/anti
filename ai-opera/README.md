# ai-opera pilot

This is the tested Windows pilot, not a completed unattended orchestrator. `ai_opera.py` runs the first file task; `ai_opera_parallel.py` lets Claude Opus create a bounded task plan and runs independent Codex workers in isolated copies with file ownership checks. Runtime state is kept locally under `.ai-opera/` and `.ai-opera-parallel/` and is excluded from Git.

## Requirements

- Python 3.10+, authenticated Codex CLI, and authenticated Claude Code CLI for `goal` planning.
- Edit `ai-opera.config.json` to point `roles.worker.argv[0]` at your installed `codex.exe` if its path differs. The committed example contains the original Windows installation path.
- Run in a normal local PowerShell session with working CLI authentication and writable Codex home.

## Try the included FloristMan task

```powershell
cd ai-opera
python ai_opera.py doctor
python ai_opera.py init floristman-order.md --force
python ai_opera.py run
python ai_opera_parallel.py goal floristman-goal.md --force
python ai_opera_parallel.py status
python verify_site.py
```

`--force` replaces the local run state. Review your local state before using it on an existing run. For an already generated site, skip the single-worker `init` and `run` steps and start with `goal`. See [parallel workflow](README-parallel.md), [pilot notes](RUNME.md), and [observed test result](TEST_RESULT.md). The original design is in [`docs/design-v1.md`](docs/design-v1.md); its future capabilities are not all implemented.

The `site/` directory is a bundled example and also appears as the standalone project under [`../projects/floristman/`](../projects/floristman/). The code currently expects the example site beside the runner.
