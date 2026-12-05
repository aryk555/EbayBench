"""Count raw first-offer activity without inspecting any seller responses."""
import argparse
from collections import Counter
import csv
import gzip
from itertools import groupby
import json
from operator import itemgetter
from pathlib import Path

from frame import hashfile


def census(archive):
    counts = Counter()
    sellers = set()
    with gzip.open(archive, "rt", newline="") as stream:
        source = csv.reader(stream)
        header = next(source)
        item, seller, kind, opened = (
            header.index(column)
            for column in ("anon_item_id", "anon_slr_id", "offr_type_id", "src_cre_date")
        )
        for person, rows in groupby(source, key=itemgetter(seller)):
            if person in sellers:
                raise ValueError("Source is not contiguous by seller")
            sellers.add(person)
            pre, post = set(), set()
            for row in rows:
                counts["event_rows"] += 1
                if row[kind] != "0":
                    continue
                counts["opening_event_rows"] += 1
                year = row[opened][5:9]
                if year == "2012":
                    pre.add(row[item])
                elif year == "2013":
                    post.add(row[item])
                else:
                    raise ValueError("Unexpected timestamp outside the 2012–13 source period")
            counts["sellers_with_initial_buyer_offer"] += bool(pre or post)
            counts["distinct_seller_listing_pairs_with_initial_buyer_offers"] += len(pre | post)
            if len(post) >= 3:
                counts["sellers_with_at_least_5_past_and_3_future_open_offer_listings"] += len(pre) >= 5
                counts["sellers_with_at_least_20_past_and_3_future_open_offer_listings"] += (
                    len(pre) >= 20
                )
    return dict(
        source=archive.name,
        sha256=hashfile(archive),
        raw_sellers_with_any_event=len(sellers),
        cutoff="2013-01-01",
        **counts
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("threads", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(census(args.threads), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(report)
    print(report, end="")


if __name__ == "__main__":
    main()
