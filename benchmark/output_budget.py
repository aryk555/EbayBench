"""Diagnose output truncation on development offers, then repeat the sealed 60-offer cohort."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from hosted import EXTRA_MODELS, ROOT, RUNS, model_info, rows, save, stamp

STUDY = RUNS / "deadline"
PLAN = {
    "protocol": "output-budget-sensitivity/v1",
    "scope": "Post-hoc sensitivity to the 1024-token output limit in the original deployment.",
    "frozen_targets": "runs/deadline/stage20_requests.txt",
    "common_cap": 4096,
    "development": "Three lowest SHA256('ebay-cap-dev/' + request) per condition in the disjoint development frame.",
    "selection": "One fixed 4096-token limit for both API models. Development format counts are descriptive and cannot change the limit or which test offers are retained.",
    "primary_metric": "All 180 terminal predictions for that model; invalid outputs count as wrong.",
    "generation": "One fresh user message, same model, task prompt and temperature zero. Only generation cap changes.",
}

def budget_plan(model):
    if model not in {info[0] for info in EXTRA_MODELS.values()}:
        return PLAN
    return dict(PLAN, protocol="output-budget-sensitivity/open-extension-v1",
                selection="Fixed 4096-token allowance for Kimi and GLM on the original frozen 60 offers. The identical two-cap comparison was registered before either model's higher-cap calls.")
def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", choices=["qwen", "deepseek", *EXTRA_MODELS])
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    name, endpoint = model_info(args.model)
    dev = STUDY / "development"
    public = {r["request"]: r for r in rows(dev / "requests.jsonl")}
    arm = {r["request"]: r["condition"] for r in rows(dev / "assignments.jsonl")}
    rank = lambda rid: sha256(("ebay-cap-dev/" + rid).encode()).digest()
    dev_ids = [rid for condition in ("none", "own5", "matched5")
               for rid in sorted((rid for rid in public if arm[rid] == condition), key=rank)[:3]]
    targets = {r["request"]: r for r in rows(STUDY / "frame/requests.jsonl")}
    ids = (STUDY / "stage20_requests.txt").read_text().splitlines()
    assert len(set(dev_ids)) == 9 and len(set(ids)) == 180 and set(dev_ids).isdisjoint(ids)
    if args.check:
        print(json.dumps(dict(model=name, dev=len(dev_ids), test=len(ids), protocol=PLAN["protocol"])))
        return
    base = RUNS / "sensitivity" / args.model
    def evaluate(tag, cap, data):
        out = base / tag
        out.mkdir(parents=True, exist_ok=True)
        src = out / "blind_requests.jsonl"
        frozen = "".join(json.dumps(r, sort_keys=True) + "\n" for r in data)
        if src.exists() and src.read_text() != frozen:
            raise ValueError("Blinded requests changed for " + tag)
        src.write_text(frozen)
        cmd = [sys.executable, "-u", str(ROOT / "benchmark/infer.py"), "--provider", "modal",
               "--endpoint", endpoint, "--model", name, "--requests", str(src), "--out", str(out),
               "--temperature", "0", "--max-output-tokens", str(cap), "--jobs", "3", "--rpm", "36",
               "--timeout", "300", "--export-seconds", "15"]
        subprocess.run(cmd, check=True)
        received = list(rows(out / "predictions.jsonl"))
        assert len(received) == len(data) and {r["request"] for r in received} == {r["request"] for r in data}
        return received
    config = dict(**budget_plan(name), model=name, endpoint=endpoint, development_requests=dev_ids,
                  request_set_sha256=sha256(("\n".join(ids) + "\n").encode()).hexdigest())
    save(base / "plan.json", config)
    cap = PLAN["common_cap"]
    received = evaluate("dev-" + str(cap), cap, [public[i] for i in dev_ids])
    good = Counter(arm[r["request"]] for r in received if r["kind"] == "valid")
    save(base / "selection.json", stamp(dict(generation_cap=cap, valid_dev_by_condition=good)))
    for start in range(0, len(ids), 60):
        evaluate("test-" + str(start // 60), cap, [targets[i] for i in ids[start:start+60]])
    save(base / "status.json", stamp(dict(phase="complete", test_offers=60, test_predictions=len(ids))))


if __name__ == "__main__":
    main()
