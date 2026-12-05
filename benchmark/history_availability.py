"""Count feasible history lengths on the unchanged offers in the expanded test frame."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import frame


LENGTHS = (5, 10, 15, 20)
ROOT = Path(__file__).resolve().parents[1]


def comparable_count(asks, target_ask):
    return bisect_right(asks, 2 * target_ask) - bisect_left(asks, target_ask / 2)


def coverage(db, directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    links = directory / "history_links.jsonl"
    assert frame.hashfile(links) == manifest["frozen_sha256"][links.name]
    ingest = json.loads(db.execute("SELECT value FROM meta WHERE name='ingest'").fetchone()[0])
    assert ingest["source"] == manifest["source"] and ingest["flow"] == manifest["source_flow"]
    assert manifest["run_kind"] == "expanded" and manifest["split"] == "test"

    donor_for = {r["case"]: r["donor"] for r in frame.json_rows(links)}
    target_counts = Counter()
    targets = []
    target_query = """
        SELECT seller, item, thread, category, ask FROM obs
        WHERE role='test' AND split='target' AND start >= ?
    """
    for seller, item, thread, category, ask in db.execute(target_query, (manifest["cutoff"],)):
        case = frame.rank("full-case", "expanded", "test", seller, item, thread)[:18]
        if case in donor_for:
            target_counts[seller] += 1
            targets.append((case, seller, category, ask))
    assert {t[0] for t in targets} == donor_for.keys()
    assert len(targets) == len(donor_for) == manifest["offers"]
    assert len(target_counts) == manifest["sellers"] and set(target_counts.values()) == {3}

    # frame.index_source deduplicates by listing before the split and fixes seller roles.
    prices = defaultdict(list)
    history_query = """
        SELECT role, seller, category, ask FROM obs
        WHERE role IN ('test','donor') AND split='history' AND completed < ?
        ORDER BY role, seller, category, ask
    """
    for role, seller, category, ask in db.execute(history_query, (manifest["cutoff"],)):
        prices[role, seller, category].append(ask)

    # frame.windows uses the same inclusive half-to-double price rule as frame.Donors.
    # A nonempty eligible donor pool guarantees frame.Donors.match can choose from its shortlist.
    spans = defaultdict(list)
    for (role, _, category), asks in prices.items():
        if role == "donor":
            for k in LENGTHS:
                spans[category, k].extend(frame.windows(asks, k).spans)
    any_donor = {key: frame.Ranges(value) for key, value in spans.items()}

    counts = {
        k: {arm: Counter() for arm in ("own_only", "original_donor", "allow_rematch")}
        for k in LENGTHS
    }
    for case, seller, category, ask in targets:
        own = comparable_count(prices["test", seller, category], ask)
        assigned = comparable_count(prices["donor", donor_for[case], category], ask)
        assert min(own, assigned) >= 5
        for k, by_arm in counts.items():
            if own < k:
                continue
            by_arm["own_only"][seller] += 1
            if assigned >= k:
                by_arm["original_donor"][seller] += 1
            if any_donor[category, k].contains(ask):
                by_arm["allow_rematch"][seller] += 1

    summary = {
        k: {
            arm: {
                "offers": sum(per_seller.values()),
                "sellers_with_any": len(per_seller),
                "sellers_with_all_three": sum(n == 3 for n in per_seller.values()),
            }
            for arm, per_seller in by_arm.items()
        }
        for k, by_arm in counts.items()
    }
    assert (
        summary[20]["allow_rematch"]["sellers_with_all_three"]
        == manifest["selected_by_stratum"]["deep"]
    )
    return {
        "frame_manifest_sha256": frame.hashfile(directory / "manifest.json"),
        "denominator": {
            "offers": len(targets),
            "sellers": len(target_counts),
            "offers_per_seller": 3,
        },
        "definitions": {
            "own_only": "Target seller has k eligible previous listings.",
            "original_donor": "Target seller and the donor in this offer's frozen history link both have k.",
            "allow_rematch": "Target seller has k and at least one seller in the frozen donor pool has k. Includes the original donor whenever eligible.",
            "eligibility": "Same category and inclusive half-to-double target asking price, history completed before the cutoff, within the frozen source and seller roles.",
        },
        "counts": summary,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache", type=Path, default=ROOT / "cache/all-events-800k-listings.sqlite"
    )
    parser.add_argument("--frame", type=Path, default=ROOT / "runs/expanded/frame")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.cache.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        print(json.dumps(coverage(db, args.frame), indent=2))
