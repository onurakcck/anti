"""Isolated, resumable two-worker executor for ai-opera task manifests.

Workers write to private snapshots. Only declared owned files are copied back.
No account credentials or API keys are copied into snapshots.
"""

import argparse
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

from ai_opera import preflight

ROOT = Path(__file__).resolve().parent
DATA = ROOT / ".ai-opera-parallel"
STATE = DATA / "state.json"
LOG = DATA / "events.jsonl"
CONFIG = ROOT / "ai-opera.config.json"
SCHEMA = ROOT / "worker-reply.schema.json"


def now():
    return datetime.now(timezone.utc).isoformat()


def save(state):
    DATA.mkdir(exist_ok=True)
    state["updated_at"] = now()
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=DATA,
                                     prefix="state-", delete=False) as stream:
        json.dump(state, stream, ensure_ascii=False, indent=2)
        temp = Path(stream.name)
    os.replace(temp, STATE)


def log(kind, **details):
    DATA.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"at": now(), "event": kind, **details}, ensure_ascii=False) + "\n")


@contextmanager
def run_lock():
    """Let the OS release the single-run lock even after a process crash."""
    DATA.mkdir(exist_ok=True)
    path = DATA / "run.lock"
    with path.open("r+b" if path.exists() else "w+b") as lock:
        if lock.seek(0, os.SEEK_END) == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise RuntimeError("Another ai-opera run is active") from exc
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise RuntimeError("Another ai-opera run is active") from exc
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def relpath(name):
    path = Path(name)
    if (path.is_absolute() or len(path.parts) < 2 or
            any(p in {"..", "."} or ":" in p for p in path.parts)):
        raise ValueError(f"Unsafe owned path: {name}")
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                *(f"LPT{i}" for i in range(1, 10))}
    if any(p != p.rstrip(" .") or p.split(".")[0].upper() in reserved for p in path.parts):
        raise ValueError(f"Windows reserved owned path: {name}")
    if path.parts[0] != "site" or any(p.startswith(".") for p in path.parts):
        raise ValueError(f"Task ownership must be under site/: {name}")
    return path.as_posix()


def validate(manifest):
    tasks = manifest.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Manifest needs tasks")
    ids, owners = set(), set()
    for task in tasks:
        ident = task.get("id", "")
        if not ident.replace("_", "").replace("-", "").isalnum() or ident in ids:
            raise ValueError(f"Invalid or duplicate task id: {ident}")
        ids.add(ident)
        if not isinstance(task.get("prompt"), str) or not task["prompt"].strip():
            raise ValueError(f"Task {ident} needs a prompt")
        owned = task.get("owns")
        if not isinstance(owned, list) or not owned:
            raise ValueError(f"Task {ident} needs owned files")
        for name in owned:
            normalized = relpath(name)
            folded = normalized.casefold()
            if any(folded == prior or folded.startswith(prior + "/") or
                   prior.startswith(folded + "/") for prior in owners):
                raise ValueError(f"Two tasks own {normalized}")
            owners.add(folded)
    for task in tasks:
        deps = task.get("deps", [])
        if not isinstance(deps, list) or any(dep not in ids or dep == task["id"] for dep in deps):
            raise ValueError(f"Invalid dependency in {task['id']}")
    graph = {task["id"]: task.get("deps", []) for task in tasks}
    def visit(ident, active, visited):
        if ident in active:
            raise ValueError("Dependency cycle")
        if ident in visited:
            return
        active.add(ident)
        for dep in graph[ident]:
            visit(dep, active, visited)
        active.remove(ident)
        visited.add(ident)
    visited = set()
    for ident in graph:
        visit(ident, set(), visited)
    return tasks


def plan_goal(goal_text, cfg):
    """Ask Opus for a bounded, file-owned local task plan."""
    entry = cfg.get("roles", {}).get("opus", {})
    argv = entry.get("argv", [])
    if not argv or not (Path(argv[0]).is_file() or shutil.which(argv[0])):
        raise RuntimeError("Opus CLI is not configured or available")
    visible_files = sorted(files(ROOT))
    prompt = (
        "You are Opus, the sole ai-opera planner. Return only a JSON object with "
        "a tasks array. Every task has id, prompt, owns (exact site/ file paths), "
        "and deps (task ids). Split only truly independent edits into parallel "
        "tasks, at most two executing at once. Never give two tasks the same file. "
        "Keep plans small, local and verifiable; no deployment, credential work, "
        "paid API, or unverified business claims. Workers receive private copies "
        "of the current site and only owned files are merged. For unclear product "
        "facts, write an explicit review artifact instead of inventing details. "
        "Do not assign files outside site/.\n"
        f"CURRENT SITE FILES: {json.dumps(visible_files)}\nGOAL:\n{goal_text}"
    )
    try:
        proc = subprocess.run(argv + [prompt], cwd=ROOT, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=int(cfg.get("plan_timeout_seconds", 180)), check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Opus plan call failed: {exc}") from exc
    if proc.returncode:
        raise RuntimeError(f"Opus exited {proc.returncode}: {proc.stderr[-250:]}")
    envelope = json.loads(proc.stdout)
    if envelope.get("is_error"):
        raise RuntimeError(f"Opus returned an error: {envelope.get('subtype', 'unknown')}")
    raw = envelope.get("result")
    if not isinstance(raw, str):
        raise ValueError("Opus response has no text result")
    raw = raw.strip()
    if raw.startswith("```"):
        raw = "\n".join(raw.splitlines()[1:-1]).strip()
    manifest = json.loads(raw)
    manifest["goal"] = goal_text
    validate(manifest)
    return manifest


def initialize(manifest, force=False):
    tasks = validate(manifest)
    if STATE.exists() and not force:
        raise ValueError("state exists; explicit --force is needed for a new run")
    if STATE.exists():
        DATA.mkdir(exist_ok=True)
        backup = DATA / f"state-backup-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}.json"
        backup.write_bytes(STATE.read_bytes())
    save({"manifest": manifest, "tasks": {t["id"]: {"status": "pending", "attempts": 0}
                                             for t in tasks}, "status": "ready"})
    log("initialized", count=len(tasks))
    print(f"ai-opera | ready | tasks:{len(tasks)}")


def files(folder):
    site = folder / "site"
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in site.rglob("*") if p.is_file() and not p.is_symlink()} if site.exists() else {}


def invoke(task, cfg, attempt):
    """Perform one isolated worker attempt; return result for serial state commit."""
    ident = task["id"]
    stage = DATA / "runs" / f"{ident}-{attempt}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
    stage.mkdir(parents=True)
    if (ROOT / "site").exists():
        shutil.copytree(ROOT / "site", stage / "site")
    before = files(stage)
    output = stage / "reply.json"
    worker = cfg["roles"]["worker"]
    if worker.get("driver") != "codex":
        raise ValueError("Parallel file runner currently supports the Codex worker only")
    argv = [x.replace("{output}", str(output)) for x in worker["argv"]]
    if "--output-schema" not in argv or "{output}" not in " ".join(worker["argv"]):
        raise ValueError("Codex output schema and output file are required")
    schema_position = argv.index("--output-schema") + 1
    argv[schema_position] = str(SCHEMA)
    prompt = ("You are an ai-opera worker in an isolated project snapshot. "
              "Only modify these owned files: " + ", ".join(task["owns"]) + ". "
              "Do not modify any other file. Implement and check the task. "
              "Return JSON with status, result and question as specified by the output schema. "
              "Never publish or use paid APIs.\nTASK:\n" + task["prompt"])
    try:
        proc = subprocess.run(argv + [prompt], cwd=stage, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=int(cfg.get("timeout_seconds", 600)), check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"{ident}: {type(exc).__name__}: {exc}") from exc
    if proc.returncode:
        raise RuntimeError(f"{ident}: CLI exit {proc.returncode}: {proc.stderr[-250:]}")
    reply = json.loads(output.read_text(encoding="utf-8"))
    if reply.get("status") != "done":
        raise RuntimeError(f"{ident}: needs Opus decision: {reply.get('question', '')}")
    after = files(stage)
    changed = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
    owned = {relpath(name) for name in task["owns"]}
    if not changed or not changed <= owned or any(name not in after for name in changed):
        raise RuntimeError(f"{ident}: unexpected, missing or absent changes: {sorted(changed)}")
    if any((stage / name).is_symlink() for name in changed):
        raise RuntimeError(f"{ident}: symlink output is not allowed")
    return {"stage": str(stage), "changed": sorted(changed),
            "baseline": {name: before.get(name) for name in changed},
            "hashes": {name: after[name] for name in changed}, "result": reply.get("result", "")}


def commit_prepared(entry):
    stage = Path(entry["prepared"]["stage"])
    for name, expected in entry["prepared"]["hashes"].items():
        source = stage / name
        if source.is_symlink() or not source.is_file() or not source.resolve().is_relative_to(stage.resolve()):
            raise RuntimeError(f"Unsafe prepared file: {name}")
        content = source.read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            raise RuntimeError(f"Prepared content changed: {name}")
        target = ROOT / name
        current = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        baseline = entry["prepared"].get("baseline", {}).get(name)
        if current not in {baseline, expected}:
            raise RuntimeError(f"Owned file changed while worker was running: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            stream.write(content)
            temp = Path(stream.name)
        os.replace(temp, target)
    entry["status"] = "done"
    entry["result"] = entry["prepared"]["result"]


def run():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8"))
    tasks = validate(state["manifest"])
    by_id = {t["id"]: t for t in tasks}
    for ident, entry in state["tasks"].items():
        if entry["status"] == "prepared":
            try:
                commit_prepared(entry)
                log("recovered", task=ident)
            except (OSError, RuntimeError) as exc:
                entry["status"] = "blocked"
                entry["error"] = f"Prepared output needs review: {exc}"
                log("recovery_blocked", task=ident, error=entry["error"])
            save(state)
        elif entry["status"] == "running":
            entry["status"] = "pending"  # previous process ended; old private snapshot is never merged
            save(state)
        elif entry["status"] == "failed" and entry["attempts"] < 2:
            entry["status"] = "pending"  # explicit second `run` retries once
            save(state)
    if any(entry["status"] == "pending" for entry in state["tasks"].values()):
        issues = preflight(cfg)
        if issues:
            print("ai-opera | preflight failed | " + " ".join(issues))
            return 2
    while True:
        ready = [t for t in tasks if state["tasks"][t["id"]]["status"] == "pending"
                 and all(state["tasks"][dep]["status"] == "done" for dep in t.get("deps", []))]
        if not ready:
            break
        batch = ready[:2]
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {}
            for task in batch:
                entry = state["tasks"][task["id"]]
                entry["attempts"] += 1
                entry["status"] = "running"
                save(state)
                log("started", task=task["id"], attempt=entry["attempts"])
                futures[pool.submit(invoke, task, cfg, entry["attempts"])] = task["id"]
            for future in as_completed(futures):
                ident = futures[future]
                entry = state["tasks"][ident]
                try:
                    entry["prepared"] = future.result()
                    entry["status"] = "prepared"
                    save(state)
                    commit_prepared(entry)
                    log("completed", task=ident, changed=entry["prepared"]["changed"])
                except Exception as exc:
                    entry["error"] = str(exc)
                    entry["status"] = "blocked" if entry["attempts"] >= 2 else "failed"
                    log("failed", task=ident, error=entry["error"])
                save(state)
        if any(state["tasks"][t["id"]]["status"] in {"failed", "blocked"} for t in batch):
            break  # Never automatically repeat a model failure.
    statuses = {ident: entry["status"] for ident, entry in state["tasks"].items()}
    state["status"] = "done" if all(s == "done" for s in statuses.values()) else "paused"
    save(state)
    print("ai-opera | " + state["status"] + " | " + " ".join(f"{k}:{v}" for k, v in statuses.items()))
    return 0 if state["status"] == "done" else 2


def main():
    parser = argparse.ArgumentParser(description="ai-opera isolated parallel runner")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("manifest", type=Path)
    init.add_argument("--force", action="store_true")
    goal = sub.add_parser("goal")
    goal.add_argument("goal_file", type=Path)
    goal.add_argument("--force", action="store_true")
    sub.add_parser("run")
    sub.add_parser("status")
    args = parser.parse_args()
    if args.command == "init":
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        with run_lock():
            initialize(manifest, force=args.force)
    elif args.command == "goal":
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        with run_lock():
            issues = preflight(cfg)
            if issues:
                parser.error(" ".join(issues))
            if STATE.exists() and not args.force:
                parser.error("state exists; use --force to archive it for a new goal")
            goal_text = args.goal_file.read_text(encoding="utf-8").strip()
            if not goal_text:
                parser.error("empty goal")
            manifest = plan_goal(goal_text, cfg)
            initialize(manifest, force=args.force)
            DATA.joinpath("opus-plan.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            sys.exit(run())
    elif args.command == "run":
        with run_lock():
            sys.exit(run())
    else:
        state = json.loads(STATE.read_text(encoding="utf-8"))
        print("ai-opera | " + state["status"] + " | " + " ".join(
            f"{ident}:{entry['status']}" for ident, entry in state["tasks"].items()))


if __name__ == "__main__":
    main()
