"""Verify every frozen answer and model prompt against the original eBay CSVs."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import chain, islice
import json
from pathlib import Path

from frame import CUTOFF, features, hashfile, json_rows, pilot_sellers
from build import extract_thread
from predict import prompt


ARM_SIZE = {"none": 0, "own5": 5, "matched5": 5, "own20": 20, "matched20": 20}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_rows(directory, name, field):
    records = {}
    for row in json_rows(directory / name):
        key = row[field]
        require(key not in records, f"Duplicate {field} in {name}: {key}")
        records[key] = row
    return records


def verify_sources(listings_path, threads_path, limits, observations):
    wanted = {(r["item"], r["seller"], r["thread"]): r for r in observations}
    items = {k[0] for k in wanted}
    listings = {}
    with gzip.open(listings_path, "rt", newline="") as stream:
        for row in islice(csv.DictReader(stream), limits["listing_limit"]):
            item = row["anon_item_id"]
            if item in items:
                require(item not in listings, f"Duplicate source listing: {item}")
                listings[item] = dict(
                    seller=row["anon_slr_id"],
                    us=row["slr_us"],
                    revised=row["bin_rev"],
                    ask=row["start_price_usd"],
                    category=row["meta_categ_id"],
                    start=row["auct_start_dt"],
                )
    require(items == listings.keys(), "A frozen listing was absent from the supplied listings source.")
    groups = defaultdict(list)
    with gzip.open(threads_path, "rt", newline="") as stream:
        for row in islice(csv.DictReader(stream), limits["thread_limit"]):
            key = (row["anon_item_id"], row["anon_slr_id"], row["anon_thread_id"])
            if key in wanted:
                groups[key].append(row)
    require(wanted.keys() == groups.keys(), "A frozen negotiation was absent from the event source.")
    for key, expected in wanted.items():
        actual = extract_thread(groups[key], listings[key[0]])
        require(
            isinstance(actual, dict) and all(expected[c] == v for c, v in actual.items()),
            f"Frozen record disagrees with the source: {key}",
        )
    return len(wanted), sum(len(rows) for rows in groups.values())


def audit(directory, listings, threads):
    manifest = json.loads((directory / "manifest.json").read_text())
    for filename, digest in manifest["frozen_sha256"].items():
        require(hashfile(directory / filename) == digest, f"File hash mismatch: {filename}")
    jobs = unique_rows(directory, "requests.jsonl", "request")
    answers = unique_rows(directory, "answer_key.jsonl", "case")
    links = unique_rows(directory, "history_links.jsonl", "case")
    histories = {}
    seller_threads = defaultdict(list)
    for row in json_rows(directory / "history_records.jsonl"):
        key = (row["seller"], row["item"], row["thread"])
        require(key not in histories, f"Duplicate negotiation: {key}")
        histories[key] = row
        seller_threads[row["seller"], row["thread"]].append(row)
    assignments = unique_rows(directory, "assignments.jsonl", "request")
    require(jobs.keys() == assignments.keys() and links.keys() == answers.keys(), "Unpaired records.")
    target_counts = Counter(r["seller"] for r in answers.values())
    donors = {r["donor"] for r in links.values()}
    require(not (target_counts.keys() & donors), "Matched and target seller pools overlap.")
    require(
        not ((target_counts.keys() | donors) & pilot_sellers()),
        "An old pilot seller appears in this cohort.",
    )
    expected_per_seller = 3 if manifest["split"] == "test" else 1
    require(set(target_counts.values()) == {expected_per_seller}, "Unexpected seller-cluster sizes.")
    items = {r["item"] for r in answers.values()}
    require(len(items) == len(answers), "Duplicate target listing.")
    require(items.isdisjoint(r["item"] for r in histories.values()), "Target/history listing overlap.")
    arms_by_case = defaultdict(list)
    for request, assignment in assignments.items():
        case = assignment["case"]
        arm = assignment["condition"]
        arms_by_case[case].append(arm)
        answer, link, job = answers[case], links[case], jobs[request]
        require(
            set(job) == {"request", "prior", "target"}, f"Unexpected model-visible fields: {request}"
        )
        require(
            len(job["prior"]) == ARM_SIZE[arm] and job["target"] == features(answer),
            f"Model context has incorrect target or history length: {request}",
        )
        require(
            hashlib.sha256(prompt(job).encode()).hexdigest() == assignment["prompt_sha256"],
            f"Model prompt hash mismatch: {request}",
        )
        if arm == "none":
            continue
        own = arm.startswith("own")
        seller = answer["seller"] if own else link["donor"]
        prefix = "own" if own else "matched"
        tids = link[prefix][-ARM_SIZE[arm] :]
        if prefix + "_items" in link:
            linked_items = link[prefix + "_items"][-ARM_SIZE[arm] :]
            sequence = [histories[seller, item, tid] for item, tid in zip(linked_items, tids)]
        else:
            require(
                all(len(seller_threads[seller, tid]) == 1 for tid in tids),
                f"Ambiguous archived seller + thread link: {request}",
            )
            sequence = [seller_threads[seller, tid][0] for tid in tids]
        require(len({r["item"] for r in sequence}) == len(sequence), "Within-history listing reused.")
        require(
            all(
                r["seller"] == seller
                and r["completed"] < CUTOFF <= answer["start"] <= answer["opened"]
                and r["category"] == answer["category"]
                and answer["ask"] / 2 <= r["ask"] <= answer["ask"] * 2
                for r in sequence
            ),
            f"Seller, timing, category or asking-price caliper mismatch: {request}",
        )
        require(
            sequence == sorted(sequence, key=lambda r: (r["completed"], r["thread"])),
            f"History out of chronological order: {request}",
        )
        require(
            job["prior"]
            == [dict(**features(r), action=r["action"], counter=r["counter"]) for r in sequence],
            f"Model-visible history mismatch: {request}",
        )
    for case, answer in answers.items():
        expected_arms = set(ARM_SIZE) if answer["stratum"] == "deep" else {"none", "own5", "matched5"}
        require(sorted(arms_by_case[case]) == sorted(expected_arms), f"Incomplete design: {case}")
    negotiations, row_count = verify_sources(
        listings, threads, manifest["source"], chain(answers.values(), histories.values())
    )
    return dict(
        verified_targets=len(answers),
        verified_independent_sellers=len(target_counts),
        verified_source_negotiations=negotiations,
        verified_raw_offer_rows=row_count,
        verified_prompt_hashes=len(assignments),
        frozen_source_sha256=manifest["frozen_sha256"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frame", type=Path)
    parser.add_argument("--listings", required=True, type=Path)
    parser.add_argument("--threads", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="Optional JSON verification receipt")
    args = parser.parse_args()
    report = json.dumps(audit(args.frame, args.listings, args.threads), indent=2) + "\n"
    if args.output:
        args.output.write_text(report)
    print(report, end="")


if __name__ == "__main__":
    main()
