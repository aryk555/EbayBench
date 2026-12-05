"""Harbor metric for independently graded offer-condition tasks."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median

EXPECTED_ARM_MASKS = ()
ARMS = ("none", "own5", "matched5", "own20", "matched20")


def aggregate(records, expected_masks=EXPECTED_ARM_MASKS):
    def tally(group, prefix):
        decided = sum(r.get("terminal", 0) for r in group)
        missing = len(group) - decided
        invalid = sum(r.get("invalid", 0) for r in group)
        correct = sum(r.get("action_correct", 0) for r in group)
        actual = sum(r.get("actual_counter", 0) for r in group)
        hits = [r for r in group if r.get("counter_hit")]
        stats = dict(
            tasks=len(group),
            terminal=decided,
            missing=missing,
            invalid=invalid,
            action_correct=correct,
            observed_actual_counters=actual,
            counter_hits=len(hits),
            price_error_n=len(hits),
        )
        if group and not missing:
            stats["action_accuracy_pct"] = 100 * correct / len(group)
            if actual:
                stats["counter_recall_pct"] = 100 * len(hits) / actual
            if hits:
                stats["median_abs_price_error_pct_ask"] = median(
                    r["price_error_pct_ask"] for r in hits
                )
        for k, v in stats.items():
            result[prefix + k] = v

    result = {}
    records = [r or {} for r in records]
    if expected_masks:
        # Plain Harbor may omit unrewarded trials entirely. The data exporter
        # seals the roster in this metric so omissions cannot inflate accuracy.
        submitted = {}
        for r in records:
            if "case_index" not in r and "arm_index" not in r:
                continue
            pair = r["case_index"], r["arm_index"]
            case, arm = pair
            if (
                not 1 <= case <= len(expected_masks)
                or not 0 <= arm < len(ARMS)
                or not expected_masks[case - 1] & (1 << arm)
                or pair in submitted
            ):
                raise ValueError("Duplicate or unexpected case/condition reward")
            submitted[pair] = r
        records = [
            submitted.get((case, arm), {})
            for case, mask in enumerate(expected_masks, 1)
            for arm in range(len(ARMS))
            if mask & (1 << arm)
        ]
    tally(records, "overall_")
    # An infrastructure-level null has no condition identifier. Wait for
    # complete coverage before publishing any condition percentage.
    if not records or any(r.get("terminal") != 1 for r in records):
        return result
    by_case = defaultdict(dict)
    for i, arm in enumerate(ARMS):
        group = [r for r in records if r.get("arm_index") == i and r.get("case_index", 0) >= 1]
        if group:
            tally(group, arm + "_")
        for r in group:
            case = r["case_index"]
            if arm in by_case[case]:
                raise ValueError("Duplicate case/condition in reward stream")
            by_case[case][arm] = r
    for length in (5, 20):
        real, other = f"own{length}", f"matched{length}"
        triples = [v for v in by_case.values() if {real, other, "none"} <= set(v)]
        if not triples:
            continue
        prefix = f"paired{length}_"
        result[prefix + "n"] = len(triples)
        for comparator in (other, "none"):
            fixed = sum(
                v[real]["action_correct"] == 1 and v[comparator]["action_correct"] == 0
                for v in triples
            )
            spoiled = sum(
                v[real]["action_correct"] == 0 and v[comparator]["action_correct"] == 1
                for v in triples
            )
            result[prefix + comparator + "_fixed"] = fixed
            result[prefix + comparator + "_spoiled"] = spoiled
            result[prefix + comparator + "_delta_pp"] = 100 * (fixed - spoiled) / len(triples)
        shared = [v for v in triples if all(v[arm]["counter_hit"] for arm in (real, other, "none"))]
        result[prefix + "shared_true_counter_n"] = len(shared)
        if shared:
            for arm in (real, other, "none"):
                result[prefix + arm + "_shared_median_error_pct_ask"] = median(
                    v[arm]["price_error_pct_ask"] for v in shared
                )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("-i", required=True, type=Path)
    p.add_argument("-o", required=True, type=Path)
    a = p.parse_args()
    scores = [json.loads(s) for s in a.i.read_text().splitlines() if s.strip()]
    a.o.write_text(json.dumps(aggregate(scores), allow_nan=False) + "\n")
