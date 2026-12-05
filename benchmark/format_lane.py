"""Prospectively check output reliability on distinct development offers and rerun all arms."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import hosted
from infer import packed

BASE = hosted.RUNS / "format-repair"
MODELS = ("deepseek", "qwen", "kimi", "glm")
OPTIONS = {"direct": ("schema-direct", 8192), "reasoning": ("schema", 16384)}
ARMS = ("own5", "matched5", "none")


def sample_dev():
    frame = hosted.RUNS / "deadline/development"
    cards = {x["request"]: x for x in hosted.rows(frame / "requests.jsonl")}
    assignment = {x["request"]: x["condition"] for x in hosted.rows(frame / "assignments.jsonl")}
    order = lambda rid: sha256(("format-v1/" + rid).encode()).digest()
    rosters = [sorted((rid for rid in assignment if assignment[rid] == arm), key=order)[:30] for arm in ARMS]
    ids = [rid for group in zip(*rosters) for rid in group]
    assert len(ids) == len(set(ids)) == 90
    return [cards[rid] for rid in ids], assignment


def evaluate(provider, profile, requests, output, jobs=1, limit=None):
    output.mkdir(parents=True, exist_ok=True)
    path = output / "blind_requests.jsonl"
    data = "".join(packed(r) + "\n" for r in requests)
    if path.exists() and path.read_text() != data:
        raise ValueError("Blinded offer list changed.")
    path.write_text(data)
    name, endpoint = hosted.model_info(provider)
    mode, cap = OPTIONS[profile]
    command = [sys.executable, "-u", str(hosted.ROOT / "benchmark/infer.py"),
               "--provider", "modal", "--model", name, "--endpoint", endpoint, "--requests", str(path),
               "--out", str(output), "--temperature", "0", "--max-output-tokens", str(cap),
               "--output-mode", mode, "--jobs", str(jobs), "--rpm", str(60*jobs), "--timeout", "240"]
    if limit is not None:
        command += ["--limit", str(limit)]
    return subprocess.run(command).returncode


def dev(provider, profile):
    cards, assignment = sample_dev()
    out = BASE / "dev" / profile / provider
    # An unsupported request format requires only one probe. No label is read.
    code = evaluate(provider, profile, cards, out, limit=1)
    log = out / "predictions.jsonl"
    if code == 0:
        code = evaluate(provider, profile, cards, out, jobs=1)
    finished = list(hosted.rows(log)) if log.exists() else []
    valid = Counter(assignment[r["request"]] for r in finished if r["kind"] == "valid")
    tokens, thought, lengths = [], 0, 0
    for r in finished:
        envelope = json.loads(r["provider_body"])
        if not envelope.get("choices"):
            continue
        choice = envelope["choices"][0]
        message = choice["message"]
        thought += bool(message.get("reasoning") or message.get("reasoning_content"))
        lengths += choice.get("finish_reason") == "length"
        tokens.append(envelope.get("usage", {}).get("completion_tokens", 0))
    result = dict(provider=provider, model=hosted.model_info(provider)[0], profile=profile,
                  expected=90, received=len(finished), valid_per_arm=dict(valid),
                  server_returned_reasoning=thought, length_stops=lengths,
                  output_tokens=sum(tokens), status_code=code, passed=(
                      code == 0 and len(finished) == 90 and sum(valid.values()) >= 89
                      and all(valid[arm] >= 29 for arm in ARMS)))
    hosted.save(out / "qualification.json", result)
    print(packed(result))


def selected():
    for name in OPTIONS:
        files = [BASE / "dev" / name / provider / "qualification.json" for provider in MODELS]
        if not all(p.exists() for p in files):
            return None
        if all(json.loads(p.read_text())["passed"] for p in files):
            return name
    return None


def test(provider, stage, jobs):
    profile = selected()
    if not profile:
        raise SystemExit("No common development-qualified response configuration.")
    family, _, groups = hosted.get_lanes(stage)
    base = BASE / "test" / profile / provider / family
    for name, batch in groups:
        out = base / name
        if evaluate(provider, profile, batch, out, jobs=jobs):
            raise SystemExit("Incomplete API shard; first returned replies were retained.")
        rows = list(hosted.rows(out / "predictions.jsonl"))
        if {r["request"] for r in rows} != {r["request"] for r in batch} or len(rows) != len(batch):
            raise ValueError("Incomplete shard or duplicate request.")
    hosted.save(base / (stage + "-status.json"), hosted.stamp(dict(
        stage=stage, profile=profile, provider=provider, state="complete", receipts=sum(len(batch) for _, batch in groups))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["dev", "test", "selected"])
    parser.add_argument("--provider", choices=MODELS)
    parser.add_argument("--profile", choices=OPTIONS, default="direct")
    parser.add_argument("--cohort", choices=["stage20", "deadline", "expanded"], default="deadline")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.task == "selected":
        print(selected() or "pending")
    elif not args.provider:
        parser.error("--provider is required")
    elif args.task == "dev":
        dev(args.provider, args.profile)
    else:
        test(args.provider, args.cohort, args.jobs)
