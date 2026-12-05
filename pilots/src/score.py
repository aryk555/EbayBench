"""Score already-logged predictions. Resample sellers for paired percentile intervals."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import statistics
from predict import ROOT, prompt, validate


def records(p):
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def pct(a, b):
    return 100 * a / b if b else None


def quantile(values, f):
    index = (len(values) - 1) * f
    i = int(index)
    return values[i] + (values[min(i + 1, len(values) - 1)] - values[i]) * (index - i)


def comparison(rows, other, boot, seed, reference="own"):
    """Paired change in accuracy, in percentage points, resampling whole sellers."""
    groups = defaultdict(list)
    for case in rows:
        k = case["key"]
        groups[k["seller"]].append(
            int(case[reference]["action"] == k["action"])
            - int(case[other]["action"] == k["action"])
        )
    samples = [(sum(v), len(v)) for v in groups.values()]
    rng = random.Random(seed)
    estimates = []
    for _ in range(boot):
        draws = rng.choices(samples, k=len(samples))
        estimates.append(pct(sum(a for a, n in draws), sum(n for a, n in draws)))
    estimates.sort()
    diffs = [d for v in groups.values() for d in v]
    return dict(
        difference_pp=pct(sum(diffs), len(diffs)),
        fixed=diffs.count(1),
        spoiled=diffs.count(-1),
        unchanged_correctness=diffs.count(0),
        bootstrap_95_pp=[quantile(estimates, 0.025), quantile(estimates, 0.975)],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", type=Path, default=ROOT / "run/predictions.jsonl")
    ap.add_argument("--sample", type=Path, default=ROOT / "data")
    ap.add_argument("--output", type=Path, default=ROOT / "run/results.json")
    a = ap.parse_args()
    base = a.sample
    # A proof of completeness must precede opening the answer key.
    jobs = {r["request"]: r for r in records(base / "requests.jsonl")}
    preds = records(a.predictions)
    model_ids = {r["model"] for r in preds}
    if len(model_ids) != 1:
        raise ValueError("Scoring requires predictions from exactly one model identifier.")
    assert len(preds) == len(jobs) == len({r["request"] for r in preds})
    assignments = records(base / "assignments.jsonl")
    assert set(jobs) == {r["request"] for r in preds} == {r["request"] for r in assignments}
    mapping = {r["request"]: (r["case"], r["condition"]) for r in assignments}
    cases = defaultdict(dict)
    for r in preds:
        rid = r["request"]
        assert r["prompt_sha256"] == hashlib.sha256(prompt(jobs[rid]).encode()).hexdigest()
        c, cond = mapping[rid]
        assert cond not in cases[c]
        cases[c][cond] = validate(r["raw"])
    observed_arms = {r["condition"] for r in assignments}
    extended = observed_arms == {"own3", "matched3", "own20", "matched20", "none"}
    conditions = (
        ["own3", "matched3", "own20", "matched20", "none"]
        if extended
        else ["own", "matched", "none"]
    )
    assert observed_arms == set(conditions) and all(set(x) == observed_arms for x in cases.values())
    loghash = hashlib.sha256(a.predictions.read_bytes()).hexdigest()
    keys = records(base / "answer_key.jsonl")
    assert {r["case"] for r in keys} == set(cases)
    for k in keys:
        cases[k["case"]]["key"] = k
    rows = list(cases.values())
    for r in rows:
        r["seller_reference"] = {"action": r["key"]["action"], "counter_price": r["key"]["counter"]}
    actual = Counter(r["key"]["action"] for r in rows)
    real_counters = [r for r in rows if r["key"]["action"] == "counter"]
    shared = [r for r in real_counters if all(r[c]["action"] == "counter" for c in conditions)]
    result = dict(
        offers=len(rows),
        sellers=len(set(k["seller"] for k in keys)),
        actual=actual,
        model=next(iter(model_ids)),
        predictions_sha256=loghash,
        metrics={},
        paired={},
        bootstrap_draws=20000,
        bootstrap_seed=24306,
    )
    for c in [*conditions, "seller_reference"]:
        correct = sum(r[c]["action"] == r["key"]["action"] for r in rows)
        hits = {
            k: sum(r[c]["action"] == k and r["key"]["action"] == k for r in rows)
            for k in ("accept", "decline", "counter")
        }
        x = dict(
            correct=correct,
            missed=len(rows) - correct,
            gap_to_seller_actions_pp=pct(len(rows) - correct, len(rows)),
            accuracy_pct=pct(correct, len(rows)),
            by_action_correct=hits,
            by_action_accuracy_pct={k: pct(v, actual[k]) for k, v in hits.items()},
            predicted_counts=Counter(r[c]["action"] for r in rows),
        )
        if c in conditions or c == "seller_reference":

            def errs(subset):
                return [
                    100 * abs(r[c]["counter_price"] - r["key"]["counter"]) / r["key"]["ask"]
                    for r in subset
                ]

            price_sets = [
                ("correct_counters", [r for r in real_counters if r[c]["action"] == "counter"]),
                ("shared_counters", shared),
            ]
            if extended:
                for length in (3, 20):
                    arms = [f"own{length}", f"matched{length}", "none"]
                    if c in arms or c == "seller_reference":
                        common = [
                            r
                            for r in real_counters
                            if all(r[arm]["action"] == "counter" for arm in arms)
                        ]
                        price_sets.append((f"shared_{length}_counters", common))
            for name, subset in price_sets:
                e = errs(subset)
                x[name] = dict(
                    n=len(e), median_abs_price_error_pct_ask=statistics.median(e) if e else None
                )
        result["metrics"][c] = x
    pairs = [("own", "matched"), ("own", "none")]
    if extended:
        pairs = [
            ("own3", "matched3"),
            ("own3", "none"),
            ("own20", "matched20"),
            ("own20", "none"),
            ("own20", "own3"),
            ("matched20", "matched3"),
        ]
    for ref, c in pairs:
        name = f"{ref}_minus_{c}" if extended else c
        result["paired"][name] = comparison(rows, c, 20000, 24306, reference=ref)
    if extended:
        groups = defaultdict(list)
        for r in rows:

            def hit(arm):
                return int(r[arm]["action"] == r["key"]["action"])

            groups[r["key"]["seller"]].append(
                (hit("own20") - hit("matched20")) - (hit("own3") - hit("matched3"))
            )
        values = [(sum(v), len(v)) for v in groups.values()]
        rng = random.Random(24306)
        draws = []
        for _ in range(20000):
            v = rng.choices(values, k=len(values))
            draws.append(pct(sum(z[0] for z in v), sum(z[1] for z in v)))
        draws.sort()
        result["change_in_personalization_lift"] = dict(
            difference_pp=pct(sum(z[0] for z in values), sum(z[1] for z in values)),
            bootstrap_95_pp=[quantile(draws, 0.025), quantile(draws, 0.975)],
        )
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
