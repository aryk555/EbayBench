"""Run a fresh hosted Astra request per prompt. No keys, outcomes, or assignments are read."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.request
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
MODEL = "gpt-6.2-astra"
INSTRUCTION = """Predict the actual eBay seller's immediate response to the buyer's first offer. Choose the single most likely action: accept, decline, or counter. If counter, predict the actual seller's counter price in USD. Use only the information in this message. The goal is to match the seller's behavior. All amounts are in USD. Prior seller decisions, when supplied, are in chronological order. Do not use tools, files, memory, or external sources. Return exactly one JSON object with keys "action" and "counter_price". Use null for counter_price after accept or decline. Return no explanation."""
SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "action": {"type": "string", "enum": ["accept", "decline", "counter"]},
        "counter_price": {"type": ["number", "null"]},
    },
    "required": ["action", "counter_price"],
}


def prompt(row):
    def fmt(n):
        return f"${n:,.2f}"

    def item(r):
        return f"{r['category']} | asking {fmt(r['ask'])} | buyer offered {fmt(r['offer'])}"

    past = []
    for r in row["prior"]:
        outcome = r["action"] + (f" {fmt(r['counter'])}" if r["action"] == "counter" else "")
        past.append(f"{item(r)} | {outcome}")
    return (
        INSTRUCTION
        + "\n\nPrior seller decisions\n"
        + ("\n".join(past) if past else "(none)")
        + "\n\nCurrent offer\n"
        + item(row["target"])
    )


def validate(s):
    x = json.loads(s)
    if set(x) != set(SCHEMA["required"]) or x["action"] not in ("accept", "decline", "counter"):
        raise ValueError("invalid action/schema")
    price = x["counter_price"]
    if x["action"] == "counter":
        if type(price) not in (int, float) or not math.isfinite(price) or price <= 0:
            raise ValueError("invalid price")
    elif price is not None:
        raise ValueError("non-null price")
    return x


def api(s, model=MODEL):
    body = {
        "model": model,
        "input": s,
        "reasoning": {"effort": "low"},
        "store": False,
        "tools": [],
        "text": {
            "format": {
                "type": "json_schema",
                "name": "prediction",
                "strict": True,
                "schema": SCHEMA,
            }
        },
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as r:
        out = json.load(r)
    answer = "".join(
        p["text"]
        for m in out["output"]
        if m["type"] == "message"
        for p in m["content"]
        if p["type"] == "output_text"
    )
    return answer, {"response_id": out["id"], "model": out["model"]}


def cli(s, model=MODEL):
    exe = os.getenv("CODEX_APP_RUNTIME_CLI_PATH", "codex")
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        schema = folder / "schema.json"
        schema.write_text(json.dumps(SCHEMA))
        reply = folder / "reply.json"
        args = [
            exe,
            "exec",
            "--skip-git-repo-check",
            "--ephemeral",
            "--ignore-user-config",
            "--sandbox",
            "read-only",
            "-C",
            td,
            "-m",
            model,
            "-c",
            'model_reasoning_effort="low"',
            "--output-schema",
            str(schema),
            "-o",
            str(reply),
            "-",
        ]
        p = subprocess.run(args, input=s, text=True, capture_output=True, timeout=120)
        if p.returncode:
            raise RuntimeError(p.stderr[-1500:])
        return reply.read_text().strip(), {"model": model}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["cli", "api"], default="api")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--output", type=Path, default=ROOT / "run" / "predictions.jsonl")
    parser.add_argument("--requests", type=Path, default=ROOT / "data/requests.jsonl")
    args = parser.parse_args()
    rows = [json.loads(x) for x in args.requests.read_text().splitlines()]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    seen = (
        {json.loads(x)["request"] for x in args.output.read_text().splitlines()}
        if args.output.exists()
        else set()
    )

    def run(r):
        s = prompt(r)
        for attempt in range(3):
            try:
                raw, meta = (cli if args.engine == "cli" else api)(s, args.model)
                pred = validate(raw)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
        return dict(
            request=r["request"],
            raw=raw,
            prediction=pred,
            utc=dt.datetime.now(dt.timezone.utc).isoformat(),
            prompt_sha256=hashlib.sha256(s.encode()).hexdigest(),
            **meta,
        )

    with args.output.open("a") as f, ThreadPoolExecutor(args.jobs) as pool:
        for row in pool.map(run, (r for r in rows if r["request"] not in seen)):
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())


if __name__ == "__main__":
    main()
