"""Prospectively check output reliability on distinct development offers and rerun all arms."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

import hosted
from infer import answer, body, packed, sha
from predict import prompt, validate

BASE = hosted.RUNS / "format-repair"
MODELS = ("deepseek", "qwen", "kimi", "glm")
DIRECT_MODELS = ("deepseek", "qwen", "kimi")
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


def evaluate(provider, profile, requests, output, jobs=1, limit=None, config=None, timeout=240):
    output.mkdir(parents=True, exist_ok=True)
    path = output / "blind_requests.jsonl"
    data = "".join(packed(r) + "\n" for r in requests)
    if path.exists() and path.read_text() != data:
        raise ValueError("Blinded offer list changed.")
    path.write_text(data)
    name, endpoint = hosted.model_info(provider)
    mode, cap = config or OPTIONS[profile]
    command = [sys.executable, "-u", str(hosted.ROOT / "benchmark/infer.py"),
               "--provider", "modal", "--model", name, "--endpoint", endpoint, "--requests", str(path),
               "--out", str(output), "--temperature", "0", "--max-output-tokens", str(cap),
               "--output-mode", mode, "--jobs", str(jobs), "--rpm", str(60*jobs), "--timeout", str(timeout)]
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


def selected(panel="all"):
    models = DIRECT_MODELS if panel=="direct3" else MODELS
    profiles = ("direct",) if panel=="direct3" else OPTIONS
    for name in profiles:
        files = [BASE / "dev" / name / provider / "qualification.json" for provider in models]
        if not all(p.exists() for p in files):
            return None
        if all(json.loads(p.read_text())["passed"] for p in files):
            cards, assignment = sample_dev()
            prompts = {c["request"]: prompt(c) for c in cards}
            for provider, path in zip(models,files):
                record = json.loads(path.read_text())
                config = json.loads((path.parent/"settings.json").read_text())
                mode, cap = OPTIONS[name]
                if (config["output_mode"],config["max_output_tokens"],config["temperature"]) != (mode,cap,0):
                    raise ValueError("Development settings do not match selection.")
                seen, counts = set(), Counter()
                for row in hosted.rows(path.parent/"predictions.jsonl"):
                    rid = row["request"]
                    if rid in seen or rid not in prompts or row["model"]!=record["model"]:
                        raise ValueError("Development roster or model changed.")
                    seen.add(rid)
                    if row["prompt_sha256"]!=sha(prompts[rid]) or row["sent_body_sha256"]!=sha(packed(body(config,prompts[rid]))):
                        raise ValueError("Development request digest mismatch.")
                    try:
                        raw = answer(json.loads(row["provider_body"]),config["api"])
                        validate(raw)
                        valid = True
                    except (TypeError,ValueError,KeyError,IndexError):
                        valid = False
                    if (row["kind"]=="valid")!=valid:
                        raise ValueError("Development response replay failed.")
                    if valid:
                        counts[assignment[rid]]+=1
                if seen!=set(prompts) or dict(counts)!=record["valid_per_arm"] or sum(counts.values())<89:
                    raise ValueError("Development qualification file disagrees with original responses.")
            return name
    return None


def test(provider, stage, jobs, panel="all"):
    if panel=="direct3" and provider not in DIRECT_MODELS:
        raise ValueError("Provider did not qualify for the direct panel.")
    profile = selected(panel)
    if not profile:
        raise SystemExit("No common development-qualified response configuration.")
    family, _, groups = hosted.get_lanes(stage)
    base = BASE / "test" / profile / provider / family
    for position, (name, batch) in enumerate(groups, 1):
        out = base / name
        capacity = jobs
        sibling = hosted.RUNS/"hosted"/provider/"expanded/expanded-status.json"
        if stage=="expanded" and sibling.exists() and json.loads(sibling.read_text()).get("phase")=="complete":
            capacity = max(capacity,12)
        if evaluate(provider, profile, batch, out, jobs=capacity):
            raise SystemExit("Incomplete API shard; first returned replies were retained.")
        rows = list(hosted.rows(out / "predictions.jsonl"))
        if {r["request"] for r in rows} != {r["request"] for r in batch} or len(rows) != len(batch):
            raise ValueError("Incomplete shard or duplicate request.")
        if stage=="expanded" and position%5==0 and os.getenv("GITHUB_ACTIONS")=="true":
            hosted.save(base/"progress.json",hosted.stamp(dict(
                stage=stage, profile=profile, provider=provider,
                receipts=sum(len(items) for _,items in groups[:position]))))
            subprocess.run(["bash",str(hosted.ROOT/"benchmark/publish_format.sh"),
                            f"test/{profile}/{provider}"],check=True,cwd=hosted.ROOT)
    hosted.save(base / (stage + "-status.json"), hosted.stamp(dict(
        stage=stage, profile=profile, provider=provider, state="complete", receipts=sum(len(batch) for _, batch in groups))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["dev", "test", "selected"])
    parser.add_argument("--provider", choices=MODELS)
    parser.add_argument("--profile", choices=OPTIONS, default="direct")
    parser.add_argument("--cohort", choices=["stage20", "deadline", "expanded"], default="deadline")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--panel", choices=["all","direct3"], default="all")
    args = parser.parse_args()
    if args.task == "selected":
        print(selected(args.panel) or "pending")
    elif not args.provider:
        parser.error("--provider is required")
    elif args.task == "dev":
        dev(args.provider, args.profile)
    else:
        test(args.provider, args.cohort, args.jobs, args.panel)
