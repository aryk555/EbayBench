"""Run isolated model predictions on frozen, blinded inputs. Python 3.10+, POSIX."""
import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import email.utils
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import threading
import time
from urllib import error, parse, request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pilots/src"))
from predict import SCHEMA, prompt, validate

PRESETS = {
    "openai": ("responses", "https://api.openai.com/v1/responses", "OPENAI_API_KEY"),
    "anthropic": ("anthropic", "https://api.anthropic.com/v1/messages", "ANTHROPIC_API_KEY"),
    "deepseek": ("chat", "https://api.deepseek.com/chat/completions", "DEEPSEEK_API_KEY"),
    "gemini": (
        "chat",
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "GEMINI_API_KEY",
    ),
    "qwen": (
        "chat",
        "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions",
        "DASHSCOPE_API_KEY",
    ),
    "modal": ("chat", None, "MODAL_MODEL_KEY"),
    "openrouter": ("chat", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY"),
}
TRANSIENT_HTTP = {408, 409, 425, 429, 500, 502, 503, 504, 529}


def now():
    return datetime.now(timezone.utc).isoformat()


def packed(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def atomic_text(path, text):
    temp = path.with_name(path.name + ".partial")
    with temp.open("w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)


def retry_delay(headers):
    value = headers.get("Retry-After")
    if not value:
        return 1.0
    try:
        return max(float(value), 0.0)
    except ValueError:
        try:
            return max(0.0, email.utils.parsedate_to_datetime(value).timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            return 1.0


def body(settings, text):
    model = settings["model"]
    api = settings["api"]
    limit = settings["max_output_tokens"]
    if api == "responses":
        data = {
            "model": model,
            "input": text,
            "tools": [],
            "store": False,
            "max_output_tokens": limit,
            "text": {
                "format": {"type": "json_schema", "name": "prediction", "strict": True, "schema": SCHEMA}
            },
        }
    else:
        data = {"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": limit}
        if api == "anthropic" and settings.get("output_mode") == "anthropic-schema":
            data["output_config"] = {"format": {"type": "json_schema", "schema": SCHEMA}}
        if settings["json_object"]:
            data["response_format"] = {"type": "json_object"}
        if settings.get("output_mode") in ("schema", "schema-direct"):
            data["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "prediction", "strict": True, "schema": SCHEMA}}
            if settings["output_mode"] == "schema-direct":
                data["chat_template_kwargs"] = {"enable_thinking": False, "thinking": False}
    if settings["effort"]:
        if api == "responses":
            data["reasoning"] = {"effort": settings["effort"]}
        elif api == "anthropic":
            data.setdefault("output_config", {})["effort"] = settings["effort"]
        elif api == "chat":
            data["reasoning_effort"] = settings["effort"]
    if settings["temperature"] is not None:
        data["temperature"] = settings["temperature"]
    return data


def answer(data, api):
    if api == "responses":
        if data.get("status") not in (None, "completed"):
            raise ValueError(f"Provider returned non-complete response: {data.get('status')}")
        return "".join(
            part["text"]
            for item in data["output"]
            if item["type"] == "message"
            for part in item["content"]
            if part["type"] == "output_text"
        )
    if api == "anthropic":
        return "".join(p["text"] for p in data["content"] if p["type"] == "text")
    content = data["choices"][0]["message"]["content"]
    if isinstance(content, list):
        return "".join(p["text"] for p in content if p.get("type") == "text")
    if not isinstance(content, str):
        raise ValueError("Provider returned no text content")
    return content


class RateLimiter:
    def __init__(self, rpm):
        self.step = 60.0 / rpm if rpm else 0
        self.next = 0.0
        self.gate = 0.0
        self.lock = threading.Lock()
        self.cancelled = threading.Event()

    def hold(self, seconds):
        with self.lock:
            self.gate = max(self.gate, time.monotonic() + seconds)

    def acquire(self):
        while not self.cancelled.is_set():
            with self.lock:
                delay = max(self.next, self.gate) - time.monotonic()
                if delay <= 0:
                    self.next = time.monotonic() + self.step
                    return True
            self.cancelled.wait(min(delay, 1))
        return False


def call_one(settings, key, row, limiter, timeout):
    if not limiter.acquire():
        return {"kind": "cancelled"}
    started = time.monotonic()
    send = body(settings, row["text"])
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if settings["api"] == "anthropic":
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
    else:
        headers["Authorization"] = "Bearer " + key
    payload = packed(send)
    # A deterministic client identifier supports provider-side tracing. Recovery
    # after lost acknowledgements cannot guarantee one billable provider call.
    if settings["api"] == "responses":
        headers["X-Client-Request-Id"] = sha(settings["endpoint"] + row["id"] + payload)
    req = request.Request(settings["endpoint"], data=payload.encode(), headers=headers)
    res = {"utc": now(), "request": row["id"], "sent_body_sha256": sha(payload)}
    try:
        with request.urlopen(req, timeout=timeout) as reply:
            raw_body = reply.read().decode("utf-8", errors="replace")
            res.update(http=reply.status, provider_request_id=reply.headers.get("x-request-id"))
    except error.HTTPError as exc:
        reason = exc.read(16000).decode("utf-8", errors="replace").replace(key, "[redacted]")
        res.update(
            kind="transient" if exc.code in TRANSIENT_HTTP else "http_error",
            http=exc.code,
            error=reason,
            retry_after=retry_delay(exc.headers),
        )
        if exc.code == 429:
            limiter.hold(res["retry_after"])
        return res
    except (OSError, TimeoutError) as exc:
        return dict(
            res, kind="transient", error=f"{type(exc).__name__}: {exc}".replace(key, "[redacted]")
        )
    res["seconds"] = round(time.monotonic() - started, 3)
    res["provider_body"] = raw_body.replace(key, "[redacted]")
    try:
        parsed = json.loads(raw_body)
        res.update(
            response_id=parsed.get("id"),
            returned_model=parsed.get("model"),
            usage=parsed.get("usage", {}),
        )
        res["raw"] = answer(parsed, settings["api"])
        res["prediction"] = validate(res["raw"])
    except (KeyError, IndexError, ValueError, TypeError, AttributeError) as exc:
        return dict(res, kind="invalid", error=str(exc))
    return dict(res, kind="valid")


def load_inputs(path):
    rows = []
    ids = set()
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        rid = r["request"]
        if not isinstance(rid, str) or rid in ids:
            raise ValueError(f"Missing or duplicate request identifier: {rid!r}")
        ids.add(rid)
        s = prompt(r)
        rows.append({"id": rid, "text": s, "prompt_sha256": sha(s)})
    if not rows:
        raise ValueError("No frozen requests provided")
    return rows


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
      PRAGMA journal_mode=WAL;
      PRAGMA synchronous=FULL;
      CREATE TABLE IF NOT EXISTS config (name TEXT PRIMARY KEY, value TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS attempts (
        seq INTEGER PRIMARY KEY, request TEXT NOT NULL, event TEXT NOT NULL, utc TEXT, detail TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS predictions (
        request TEXT PRIMARY KEY, status TEXT NOT NULL, result TEXT NOT NULL
      );
    """
    )
    return conn


def initialize(conn, settings):
    serial = packed(settings)
    seen = conn.execute("SELECT value FROM config WHERE name='settings'").fetchone()
    if seen is not None and seen[0] != serial:
        raise ValueError("This output directory belongs to different frozen inputs or model settings")
    with conn:
        conn.execute("INSERT OR IGNORE INTO config VALUES ('settings',?)", (serial,))


def event(conn, rid, kind, detail):
    conn.execute(
        "INSERT INTO attempts (request,event,utc,detail) VALUES (?,?,?,?)",
        (rid, kind, now(), packed(detail)),
    )


def render(conn, directory, settings, total, initial, started, state, refreshed):
    counts = Counter(dict(conn.execute("SELECT status,count(*) FROM predictions GROUP BY status")))
    finished = counts["valid"] + counts["invalid"]
    speed = 60 * max(0, finished - initial) / max(0.001, time.monotonic() - started)
    status = dict(
        phase=state,
        model=settings["model"],
        provider=settings["provider"],
        utc=now(),
        planned=total,
        terminal=finished,
        valid=counts["valid"],
        invalid=counts["invalid"],
        pending=total - finished,
        session_terminal_per_minute=round(speed, 2),
        remaining_minutes_at_session_rate=round((total - finished) / speed, 1) if speed else None,
    )
    atomic_text(directory / "status.json", json.dumps(status, indent=2) + "\n")
    if refreshed:
        for name, sql in [
            ("predictions.jsonl", "SELECT result FROM predictions ORDER BY request"),
            ("attempts.jsonl", "SELECT seq,request,event,utc,detail FROM attempts ORDER BY seq"),
        ]:
            path = directory / name
            tmp = path.with_name(path.name + ".partial")
            with tmp.open("w", encoding="utf-8") as f:
                for row in conn.execute(sql):
                    if name == "predictions.jsonl":
                        print(row[0], file=f)
                    else:
                        print(
                            packed(
                                dict(
                                    seq=row[0],
                                    request=row[1],
                                    event=row[2],
                                    utc=row[3],
                                    detail=json.loads(row[4]),
                                )
                            ),
                            file=f,
                        )
                f.flush()
                os.fsync(f.fileno())
            tmp.replace(path)
    return status


def run(args):
    rows = load_inputs(args.requests)
    api, default_endpoint, default_key = PRESETS[args.provider]
    endpoint = args.endpoint or default_endpoint
    url = parse.urlsplit(endpoint or "")
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
    ):
        raise ValueError(
            "Supply an HTTPS inference endpoint without URL credentials or query parameters"
        )
    if args.json_object and api != "chat":
        raise ValueError("Requested generation setting is incompatible with this provider API")
    settings = dict(
        provider=args.provider,
        model=args.model,
        endpoint=endpoint,
        api=api,
        temperature=args.temperature,
        effort=args.effort,
        json_object=args.json_object,
        max_output_tokens=args.max_output_tokens,
        request_count=len(rows),
        prompt_set_sha256=sha(packed([(r["id"], r["prompt_sha256"]) for r in rows])),
        response_validation="first provider response, strict JSON; invalid recorded as incorrect",
        max_attempts_per_invocation=args.attempts,
    )
    if getattr(args, "output_mode", None):
        allowed = (api == "chat" and args.output_mode in ("schema", "schema-direct")) or (
            api == "anthropic" and args.output_mode == "anthropic-schema")
        if not allowed or args.json_object:
            raise ValueError("Constrained output mode is incompatible with the selected API.")
        settings["output_mode"] = args.output_mode
    if args.check:
        print(
            packed(
                dict(
                    model=args.model,
                    planned=len(rows),
                    key_present=bool(os.getenv(args.key_env or default_key)),
                    settings=settings,
                )
            )
        )
        return
    key = os.environ.get(args.key_env or default_key)
    if not key:
        raise ValueError(
            f"Missing provider credential in environment variable {args.key_env or default_key}"
        )
    directory = args.out
    directory.mkdir(parents=True, exist_ok=True)
    lock = (directory / ".runner.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    conn = connect(directory / "responses.sqlite")
    initialize(conn, settings)
    exported_settings = directory / "settings.json"
    if exported_settings.exists() and json.loads(exported_settings.read_text()) != settings:
        raise ValueError("Exported settings belong to another model or frozen sample")
    atomic_text(exported_settings, json.dumps(settings, indent=2) + "\n")
    # Rehydrate an exported append-only checkpoint if the disposable runtime
    # lost its SQLite file. Check the settings fingerprint on each record.
    lookup = {r["id"]: r for r in rows}
    cfgsha = sha(packed(settings))
    checkpoint = directory / "predictions.jsonl"
    if checkpoint.exists():
        with conn:
            for line in checkpoint.open():
                p = json.loads(line)
                if (
                    p["config_sha256"] != cfgsha
                    or lookup[p["request"]]["prompt_sha256"] != p["prompt_sha256"]
                ):
                    raise ValueError("Prediction checkpoint fingerprint mismatch")
                old = conn.execute(
                    "SELECT result FROM predictions WHERE request=?", (p["request"],)
                ).fetchone()
                if old is not None and json.loads(old[0]) != p:
                    raise ValueError("Durable and exported predictions disagree")
                conn.execute(
                    "INSERT OR IGNORE INTO predictions VALUES (?,?,?)",
                    (p["request"], p["status"], packed(p)),
                )
    # The audit trail also survives relocation to a new machine.
    if (directory / "attempts.jsonl").exists():
        with conn:
            for line in (directory / "attempts.jsonl").open():
                a = json.loads(line)
                if a["request"] not in lookup:
                    raise ValueError("Attempt checkpoint contains an unknown request")
                columns = (a["seq"], a["request"], a["event"], a["utc"], packed(a["detail"]))
                existing = conn.execute(
                    "SELECT seq,request,event,utc,detail FROM attempts WHERE seq=?", (a["seq"],)
                ).fetchone()
                if existing is not None and tuple(existing) != columns:
                    raise ValueError("Durable and exported attempts disagree")
                conn.execute("INSERT OR IGNORE INTO attempts VALUES (?,?,?,?,?)", columns)
    request_bodies = directory / "request_bodies.jsonl"
    if not request_bodies.exists():
        tmp = request_bodies.with_name(request_bodies.name + ".partial")
        with tmp.open("w", encoding="utf-8") as f:
            for row in rows:
                print(packed({"request": row["id"], "body": body(settings, row["text"])}), file=f)
        tmp.replace(request_bodies)
    done = {row[0] for row in conn.execute("SELECT request FROM predictions")}
    queue = iter([r for r in rows[: args.limit] if r["id"] not in done])
    # These two hosted lanes checkpoint between shards. Pacing changes leave
    # frozen model inputs, generation controls and terminal answers intact.
    workflow = os.getenv("GITHUB_WORKFLOW")
    hosted_run = os.getenv("GITHUB_ACTIONS") == "true"
    parts = directory.resolve().parts
    direct_replication = (hosted_run and workflow == "Benchmark the qualified direct-answer models"
                          and args.provider == "modal" and "expanded" in parts
                          and {"format-repair", "direct", "test"}.issubset(parts))
    claude_test = (hosted_run and workflow in ("Score Claude on the original 345 offers",
                                              "Test Claude on five and ten earlier decisions")
                   and args.provider == "anthropic" and "claude" in parts and "test" in parts)
    if direct_replication or claude_test:
        args.jobs, args.rpm = (max(args.jobs, 8), max(args.rpm, 360)) if direct_replication else (7, 75)
        atomic_text(directory/"transport.json", json.dumps({
            "workers": args.jobs, "starts_per_minute": args.rpm,
            "http_429_attempt_limit": max(args.attempts, 3),
        }, indent=2)+"\n")
    limiter = RateLimiter(args.rpm)
    counts = Counter()
    started = time.monotonic()
    last_status = started
    last_dump = started
    initial = len(done)
    retries = []
    exhausted = False
    stopped = False
    pending = {}
    pool = ThreadPoolExecutor(args.jobs)
    try:
        render(conn, directory, settings, len(rows), initial, started, "running", False)
        while pending or retries or not exhausted:
            while len(pending) < args.jobs and not stopped:
                ready = next((i for i, (t, _) in enumerate(retries) if t <= time.monotonic()), None)
                if ready is not None:
                    _, row = retries.pop(ready)
                elif not exhausted:
                    row = next(queue, None)
                    if row is None:
                        exhausted = True
                        continue
                else:
                    break
                rid = row["id"]
                counts[rid] += 1
                with conn:
                    event(conn, rid, "dispatch", {"attempt_in_session": counts[rid]})
                task = pool.submit(call_one, settings, key, row, limiter, args.timeout)
                pending[task] = row
            if not pending:
                if stopped or not retries:
                    break
                time.sleep(min(1, max(0, min(t for t, _ in retries) - time.monotonic())))
                continue
            completed, _ = wait(pending, timeout=3, return_when=FIRST_COMPLETED)
            for task in completed:
                row = pending.pop(task)
                rid = row["id"]
                res = task.result()
                kind = res["kind"]
                with conn:
                    # Full raw provider JSON is preserved once in the result,
                    # while attempt logs contain only the request/transport metadata.
                    event(
                        conn,
                        rid,
                        kind,
                        {
                            k: v
                            for k, v in res.items()
                            if k not in ("provider_body", "raw", "prediction")
                        },
                    )
                    if kind in ("valid", "invalid"):
                        result = dict(
                            res,
                            request=rid,
                            model=settings["model"],
                            provider=settings["provider"],
                            status=kind,
                            config_sha256=cfgsha,
                            prompt_sha256=row["prompt_sha256"],
                        )
                        conn.execute(
                            "INSERT INTO predictions VALUES (?,?,?)", (rid, kind, packed(result))
                        )
                    elif (kind == "transient" and not stopped and
                          (counts[rid] < args.attempts or
                           ((direct_replication or claude_test) and res.get("http") == 429
                            and counts[rid] < 3))):
                        delay = max(min(30, 2 ** (counts[rid] - 1)), res.get("retry_after", 0))
                        retries.append((time.monotonic() + delay, row))
                    elif kind not in ("cancelled",):
                        stopped = True
                        limiter.cancelled.set()
                        print(
                            f"Stopped dispatch after {rid} {kind} HTTP {res.get('http','unavailable')}. See attempts.jsonl.",
                            file=sys.stderr,
                        )
            t = time.monotonic()
            if t - last_status >= 10:
                dump = t - last_dump >= args.export_seconds
                s = render(
                    conn,
                    directory,
                    settings,
                    len(rows),
                    initial,
                    started,
                    "stopping" if stopped else "running",
                    dump,
                )
                print(packed(s), flush=True)
                last_status = t
                if dump:
                    last_dump = t
            if stopped and not pending:
                break
    except BaseException:
        stopped = True
        raise
    finally:
        limiter.cancelled.set()
        pool.shutdown(wait=True, cancel_futures=True)
        final_count = conn.execute("SELECT count(*) FROM predictions").fetchone()[0]
        state = "complete" if final_count == len(rows) else "stopped" if stopped else "partial"
        s = render(conn, directory, settings, len(rows), initial, started, state, True)
        print(packed(s), flush=True)
        conn.close()
        lock.close()
    if stopped:
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--provider", choices=PRESETS, required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument(
        "--endpoint",
        help="Complete HTTPS generation endpoint. Required for workspace-specific Modal APIs.",
    )
    ap.add_argument("--key-env", help="Environment variable containing the provider's credential")
    ap.add_argument("--jobs", type=int, default=16)
    ap.add_argument(
        "--rpm",
        type=float,
        default=0,
        help="Maximum starts per minute for this worker, 0 for unrestricted",
    )
    ap.add_argument("--timeout", type=float, default=90)
    ap.add_argument("--attempts", type=int, default=3)
    ap.add_argument("--export-seconds", type=int, default=120)
    ap.add_argument(
        "--limit",
        type=int,
        help="Only run the first N frozen inputs; omit to resume the full frame later",
    )
    ap.add_argument("--effort", help="Send provider-native reasoning effort, such as low")
    ap.add_argument("--output-mode", choices=["schema", "schema-direct", "anthropic-schema"],
                    help="Request the prediction JSON schema; schema-direct also requests disabled thinking.")
    ap.add_argument("--temperature", type=float, help="Omit for the provider default")
    ap.add_argument(
        "--json-object", action="store_true", help="Enable JSON object mode on compatible chat endpoints"
    )
    ap.add_argument("--max-output-tokens", type=int, default=2048)
    ap.add_argument(
        "--check",
        action="store_true",
        help="Verify and hash inputs and settings without sending any request",
    )
    args = ap.parse_args()
    if (
        min(args.jobs, args.attempts, args.export_seconds, args.max_output_tokens, args.timeout) <= 0
        or args.rpm < 0
        or (args.limit is not None and args.limit < 0)
    ):
        ap.error("Nonpositive worker, attempt, timeout, export or token setting, or negative limit/rpm")
    try:
        run(args)
    except (ValueError, OSError) as exc:
        ap.exit(2, str(exc) + "\n")


if __name__ == "__main__":
    main()
