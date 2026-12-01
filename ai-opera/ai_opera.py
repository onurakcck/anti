"""Durable subscription-CLI dispatcher with an opt-in file worker.

No credential copying, paid API fallback or sandbox bypass is performed.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent
DATA = ROOT / ".ai-opera"
STATE = DATA / "state.json"
LOG = DATA / "events.jsonl"
CONFIG = ROOT / "ai-opera.config.json"
STAGES = {"worker", "triage", "opus", "done", "blocked"}


def preflight(cfg):
    """Fail before an attempt when this host cannot run a model worker."""
    issues = []
    if os.environ.get("CODEX_SANDBOX_NETWORK_DISABLED") == "1":
        issues.append("Bu oturumun ağ erişimi kapalı; CLI model çağrıları burada çalışmaz. "
                      "Normal Windows PowerShell oturumunda çalıştırın.")
    worker = cfg.get("roles", {}).get("worker", {})
    driver = worker.get("driver", "claude")
    argv = worker.get("argv", [])
    if not argv:
        issues.append("İşçi komutu yapılandırılmamış.")
    elif not (Path(argv[0]).is_file() or shutil.which(argv[0])):
        issues.append(f"İşçi komutu bulunamadı: {argv[0]}")
    if driver == "codex":
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        try:
            probe_dir = home / "tmp" / "ai-opera-probe"
            probe_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=probe_dir, delete=True) as f:
                f.write(b"ok")
                f.flush()
        except OSError:
            issues.append(f"Codex geçici dizinine yazılamıyor: {home / 'tmp'}. "
                          "Normal kullanıcı PowerShell oturumunda çalıştırın; "
                          "kimlik dosyalarını çalışma klasörüne kopyalamayın.")
        if not issues and argv:
            try:
                auth = subprocess.run([argv[0], "login", "status"], cwd=ROOT,
                                      capture_output=True, text=True, timeout=10,
                                      stdin=subprocess.DEVNULL, check=False)
                if auth.returncode:
                    issues.append("Codex oturumu açık değil. Normal terminalde `codex login` çalıştırın.")
            except (OSError, subprocess.TimeoutExpired):
                issues.append("Codex oturum durumu doğrulanamadı.")
    return issues


def stamp():
    return datetime.now(timezone.utc).isoformat()


def atomic_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     prefix=".tmp-", delete=False) as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
        temp = Path(f.name)
    os.replace(temp, path)


def event(kind, **fields):
    DATA.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": stamp(), "event": kind, **fields}, ensure_ascii=False) + "\n")


def load_state():
    data = json.loads(STATE.read_text(encoding="utf-8"))
    if data.get("stage") not in STAGES or data.get("version") != 1:
        raise ValueError("Unknown state version or stage")
    return data


def save(data):
    data["updated_at"] = stamp()
    atomic_json(STATE, data)


def parse_reply(raw):
    outer = json.loads(raw)
    if isinstance(outer, dict) and outer.get("is_error"):
        kind = outer.get("api_error") or outer.get("api_error_status") or "model_error"
        raise RuntimeError(f"model returned an error: {kind}")
    # Codex's output-last-message is the direct task reply; Claude wraps it.
    if isinstance(outer, dict) and any(key in outer for key in ("status", "action", "order")):
        return outer
    # Claude --output-format json wraps the actual response in `result`.
    result = outer.get("result", outer) if isinstance(outer, dict) else outer
    if isinstance(result, str):
        result = result.strip()
        if result.startswith("```"):
            lines = result.splitlines()
            result = "\n".join(lines[1:-1]).strip()
        result = json.loads(result)
    if not isinstance(result, dict):
        raise ValueError("Model did not return a JSON object")
    return result


def parse_antigravity_reply(raw):
    envelope = json.loads(raw)
    if not isinstance(envelope, dict) or envelope.get("status") != "SUCCESS":
        reason = envelope.get("error", "unknown error") if isinstance(envelope, dict) else "invalid envelope"
        raise RuntimeError(f"Antigravity returned an error: {str(reason)[:300]}")
    if isinstance(envelope.get("structured_output"), dict):
        return envelope["structured_output"]
    response = envelope.get("response")
    if not isinstance(response, str):
        raise ValueError("Antigravity response is missing")
    return parse_reply(response)


def call_model(role, prompt, cfg):
    entry = cfg["roles"][role]
    driver = entry.get("driver", "claude")
    if driver not in {"claude", "codex", "antigravity"}:
        raise RuntimeError(f"{role}: unsupported driver: {driver}")
    output = None
    if driver == "codex":
        DATA.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=DATA, prefix="codex-reply-", suffix=".json",
                                         delete=False) as f:
            output = Path(f.name)
        argv = [part.replace("{output}", str(output)) for part in entry["argv"]] + [prompt]
        if not any("{output}" in part for part in entry["argv"]):
            output.unlink(missing_ok=True)
            raise RuntimeError(f"{role}: Codex argv needs {{output}} placeholder")
    else:
        argv = entry["argv"] + [prompt]
    timeout = int(cfg.get("timeout_seconds", 60))
    try:
        try:
            proc = subprocess.run(argv, cwd=ROOT, text=True, encoding="utf-8",
                                  errors="replace", capture_output=True, stdin=subprocess.DEVNULL,
                                  timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"{role}: timed out after {timeout}s") from exc
        except OSError as exc:
            raise RuntimeError(f"{role}: executable unavailable: {exc}") from exc
        if proc.returncode:
            raise RuntimeError(f"{role}: process exited {proc.returncode}; {proc.stderr[-300:]}")
        raw = output.read_text(encoding="utf-8") if output else proc.stdout
        try:
            return parse_antigravity_reply(raw) if driver == "antigravity" else parse_reply(raw)
        except (ValueError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"{role}: invalid JSON reply") from exc
    finally:
        if output:
            output.unlink(missing_ok=True)


def prompt_for(data):
    stage = data["stage"]
    if stage == "worker":
        if data.get("file_task"):
            return ("You are the ai-opera implementation worker. Work inside this directory only. "
                    "Create the requested files and verify them. Return a JSON object only: "
                    "{\"status\":\"done\",\"result\":\"brief summary with file paths and checks\",\"question\":\"\"}. "
                    "If a critical product decision blocks progress, return "
                    "{\"status\":\"escalate\",\"result\":\"\",\"question\":\"...\"}.\nORDER:\n" + data["order"])
        return ("Sen yalnızca verilen yazılı emri yerine getiren işçisin. Dosya/araç kullanma. "
                "JSON dışında hiçbir şey yazma. Belirsizlikte karar alma; "
                "{\"status\":\"escalate\",\"question\":\"...\"} döndür. "
                "Bitirince {\"status\":\"done\",\"result\":\"...\"} döndür.\n"
                "EMİR:\n" + data["order"])
    if stage == "triage":
        return ("Sen Sonnet triyajısın. Yalnızca önceden verilen emir içinde kalan "
                "rutin açıklamayı yapabilirsin; ürün, mimari, kapsam, öncelik veya "
                "nihai tasarım kararını Opus'a gönder. Yalnızca JSON döndür: "
                "{\"action\":\"resolve\",\"instruction\":\"...\"} veya "
                "{\"action\":\"opus\",\"reason\":\"...\"}.\n"
                f"EMİR:\n{data['order']}\nSORU:\n{data['question']}")
    if stage == "opus":
        return ("Sen tek kritik karar merciisin. Soruyu karara bağla, işçiye "
                "güncellenmiş yazılı emir ver. Yalnızca JSON: "
                "{\"order\":\"...\",\"decision\":\"...\"}.\n"
                f"ÖNCEKİ EMİR:\n{data['order']}\nSORU:\n{data['question']}\n"
                f"TRİYAJ GEREKÇESİ:\n{data.get('reason', '')}")
    raise ValueError(stage)


def advance(data, reply):
    stage = data["stage"]
    if stage == "worker":
        if reply.get("status") == "done" and isinstance(reply.get("result"), str):
            data["result"] = reply["result"]
            data["stage"] = "done"
        elif reply.get("status") == "escalate" and isinstance(reply.get("question"), str):
            data["escalations"] = data.get("escalations", 0) + 1
            data["question"] = reply["question"]
            data["stage"] = "triage"
        else:
            raise ValueError("Invalid worker response")
    elif stage == "triage":
        if reply.get("action") == "resolve" and isinstance(reply.get("instruction"), str):
            data["order"] += "\n\nSONNET AÇIKLAMASI (emir sınırları içinde): " + reply["instruction"]
            data["question"] = ""
            data["stage"] = "worker"
        elif reply.get("action") == "opus" and isinstance(reply.get("reason"), str):
            data["reason"] = reply["reason"]
            data["stage"] = "opus"
        else:
            raise ValueError("Invalid triage response")
    elif stage == "opus":
        if not isinstance(reply.get("order"), str) or not isinstance(reply.get("decision"), str):
            raise ValueError("Invalid Opus response")
        data["order"] = reply["order"]
        data["decisions"].append(reply["decision"])
        data["question"] = ""
        data["stage"] = "worker"
    data["attempts"] = 0
    save(data)
    event("stage_completed", stage=stage, next_stage=data["stage"])


def run(max_steps):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    data = load_state()
    if data["stage"] not in {"done", "blocked"}:
        issues = preflight(cfg)
        if issues:
            print("ai-opera | preflight failed | " + " ".join(issues))
            return 2
    for _ in range(max_steps):
        stage = data["stage"]
        if stage in {"done", "blocked"}:
            break
        role = "worker" if stage == "worker" else stage
        if role not in cfg.get("roles", {}):
            data["error"] = f"No adapter configured for {role}"
            data["stage"] = "blocked"
            save(data)
            break
        # Persist BEFORE invoking external software: a crash cannot hide an attempt.
        data["attempts"] += 1
        data["calls_total"] = data.get("calls_total", 0) + 1
        save(data)
        event("attempt", stage=stage, number=data["attempts"], calls_total=data["calls_total"])
        try:
            reply = call_model(role, prompt_for(data), cfg)
            advance(data, reply)
            if data["stage"] == "triage" and data.get("escalations", 0) > int(cfg.get("max_escalations", 2)):
                data["error"] = "Escalation limit reached; review the order before continuing"
                data["stage"] = "blocked"
                save(data)
                event("escalation_limit")
                break
        except (RuntimeError, ValueError) as exc:
            data["error"] = str(exc)
            if data["attempts"] >= int(cfg.get("max_attempts_per_stage", 2)):
                data["stage"] = "blocked"
            save(data)
            event("attempt_failed", stage=stage, error=data["error"])
            break  # Never spin on repeated model failures.
    print(status_line(data))
    return 0 if data["stage"] == "done" else 2


def status_line(data):
    return (f"ai-opera | {data['stage']} | calls:{data.get('calls_total', 0)} "
            f"| stage-retries:{data['attempts']} | {data.get('error', '')}")


def main():
    parser = argparse.ArgumentParser(description="ai-opera text pilot")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("order_file", type=Path)
    init.add_argument("--force", action="store_true")
    runp = sub.add_parser("run")
    runp.add_argument("--max-steps", type=int, default=6)
    sub.add_parser("status")
    sub.add_parser("doctor")
    args = parser.parse_args()
    if args.command == "init":
        if STATE.exists() and not args.force:
            parser.error("state exists; use --force only for an intentionally new pilot")
        if STATE.exists():
            # An intentional reset still preserves the previous checkpoint.
            backup = DATA / ("state-backup-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f") + ".json")
            backup.write_bytes(STATE.read_bytes())
            event("checkpoint_backup", file=backup.name)
        order = args.order_file.read_text(encoding="utf-8").strip()
        if not order:
            parser.error("empty order")
        save({"version": 1, "stage": "worker", "order": order, "question": "",
              "result": "", "decisions": [], "attempts": 0, "calls_total": 0,
              "escalations": 0, "error": "",
              "file_task": bool(json.loads(CONFIG.read_text(encoding="utf-8")).get("file_task", False))})
        event("initialized")
        print("ai-opera | worker | ready")
    elif args.command == "run":
        sys.exit(run(args.max_steps))
    elif args.command == "doctor":
        issues = preflight(json.loads(CONFIG.read_text(encoding="utf-8")))
        print("ai-opera | doctor | " + ("OK" if not issues else " ".join(issues)))
        sys.exit(2 if issues else 0)
    else:
        data = load_state()
        print(status_line(data))


if __name__ == "__main__":
    main()
