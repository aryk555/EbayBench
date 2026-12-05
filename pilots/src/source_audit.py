"""Extract the original fields needed to check all scored cases and their histories."""
import argparse
from collections import defaultdict
import csv
import gzip
import json
import itertools
from pathlib import Path
from predict import ROOT
from score import records
from build import extract_thread

LIST_FIELDS = (
    "anon_item_id",
    "anon_slr_id",
    "slr_us",
    "bin_rev",
    "start_price_usd",
    "meta_categ_id",
    "auct_start_dt",
)
THREAD_FIELDS = (
    "anon_item_id",
    "anon_thread_id",
    "anon_slr_id",
    "anon_byr_id",
    "offr_type_id",
    "status_id",
    "offr_price",
    "src_cre_date",
    "response_time",
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("listings", nargs="?")
    p.add_argument("threads", nargs="?")
    p.add_argument("--length-study", action="store_true")
    a = p.parse_args()
    base = ROOT / "length_study" if a.length_study else ROOT
    data = base / "data"
    dest = base / "sources"
    dest.mkdir(exist_ok=True)
    flow = json.loads((data / "sample_flow.json").read_text())
    observations = records(data / "answer_key.jsonl") + records(data / "history_records.jsonl")

    def key(r):
        return (r["anon_slr_id"], r["anon_item_id"], r["anon_thread_id"])

    lookup = {(r["seller"], r["item"], r["thread"]): r for r in observations}
    items = {r["item"] for r in observations}
    if bool(a.listings) != bool(a.threads):
        p.error("Provide both archive paths or neither")

    def capture(source, limit, fields, predicate, outfile):
        with gzip.open(source, "rt") as stream, (dest / outfile).open("w", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=["csv_record_number", *fields])
            writer.writeheader()
            for i, row in enumerate(itertools.islice(csv.DictReader(stream), limit), 1):
                if predicate(row):
                    writer.writerow({"csv_record_number": i, **{k: row[k] for k in fields}})

    if a.listings:
        capture(
            a.listings,
            flow["listing_rows"],
            LIST_FIELDS,
            lambda r: r["anon_item_id"] in items,
            "selected_listings.csv",
        )
        capture(
            a.threads,
            flow["offer_rows"],
            THREAD_FIELDS,
            lambda r: key(r) in lookup,
            "selected_offer_rows.csv",
        )
    with (dest / "selected_listings.csv").open() as f:
        listings = {
            r["anon_item_id"]: {
                short: r[k]
                for short, k in zip(
                    ("item", "seller", "us", "revised", "ask", "category", "start"), LIST_FIELDS
                )
            }
            for r in csv.DictReader(f)
        }
    threads = defaultdict(list)
    with (dest / "selected_offer_rows.csv").open() as f:
        for r in csv.DictReader(f):
            threads[key(r)].append(r)
    assert set(threads) == set(lookup) and set(listings) == items
    for kt, want in lookup.items():
        got = extract_thread(threads[kt], listings[kt[1]])
        assert isinstance(got, dict) and all(got[k] == want[k] for k in got), kt
    print(f"Verified {len(lookup)} original negotiations across {len(listings)} distinct listings.")


if __name__ == "__main__":
    main()
