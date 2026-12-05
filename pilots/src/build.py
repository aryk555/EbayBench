"""Build frozen, blinded requests from bounded prefixes of the two NBER gzip files."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

SEED = 24306
CUTOFF = "2013-01-01"
D = Path(__file__).resolve().parents[1] / "data"
ACTIONS = {"1": "accept", "2": "decline", "7": "counter"}
EXCLUDED = {
    "0": "expired",
    "6": "automatic_decline",
    "8": "other_offer_accepted",
    "9": "automatic_accept",
}
CATEGORIES = {
    1: "Collectibles",
    99: "Everything Else",
    220: "Toys & Hobbies",
    237: "Dolls & Bears",
    260: "Stamps",
    267: "Books",
    281: "Jewelry & Watches",
    293: "Consumer Electronics",
    316: "Specialty Services",
    550: "Art",
    619: "Musical Instruments & Gear",
    625: "Cameras & Photo",
    870: "Pottery & Glass",
    888: "Sporting Goods",
    1249: "Video Games & Consoles",
    1281: "Pet Supplies",
    1305: "Tickets & Experiences",
    2984: "Baby",
    3252: "Travel",
    6000: "eBay Motors",
    10542: "Real Estate",
    11116: "Coins & Paper Money",
    11232: "DVDs & Movies",
    11233: "Music",
    11450: "Clothing, Shoes & Accessories",
    11700: "Home & Garden",
    12576: "Business & Industrial",
    14339: "Crafts",
    15032: "Cell Phones & Accessories",
    20081: "Antiques",
    26395: "Health & Beauty",
    45100: "Entertainment Memorabilia",
    58058: "Computers/Tablets & Networking",
    64482: "Sports Memorabilia, Cards & Fan Shop",
    172008: "Gift Cards & Coupons",
}


def rank(*v):
    return hashlib.sha256("|".join(map(str, (SEED, *v))).encode()).hexdigest()


def write(name, obj):
    (D / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def lines(name, rows):
    (D / name).write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def timestamp(s):
    return datetime.strptime(s, "%d%b%Y %H:%M:%S")


def pos(s):
    x = float(s)
    if not math.isfinite(x) or x <= 0:
        raise ValueError("non-positive or non-finite")
    return x


def extract_thread(rows, listing):
    """Return a typed observation or exactly one mutually exclusive rejection reason."""
    opens = [r for r in rows if r["offr_type_id"] == "0"]
    if len(opens) != 1:
        return "missing_or_duplicate_opening"
    o = opens[0]
    if o["status_id"] not in ACTIONS:
        return EXCLUDED.get(o["status_id"], "other_status_including_unmapped_withdrawals")
    if any(
        not r[f] or r[f] != o[f]
        for r in rows
        for f in ("anon_slr_id", "anon_byr_id", "anon_item_id", "anon_thread_id")
    ):
        return "ambiguous_party_or_id"
    if listing["seller"] != o["anon_slr_id"]:
        return "seller_join_mismatch"
    if listing["us"] != "1":
        return "non_us_seller"
    if listing["revised"] != "0":
        return "revised_or_unknown_asking_price"
    try:
        ask = pos(listing["ask"])
        offer = pos(o["offr_price"])
        cat = CATEGORIES.get(int(listing["category"]))
        if not cat:
            return "unknown_category"
        start = datetime.strptime(listing["start"], "%d%b%Y")
        ts = timestamp(o["src_cre_date"])
        ordered = sorted((timestamp(r["src_cre_date"]), i, r) for i, r in enumerate(rows))
        if ts < start or ordered[0][2] is not o or sum(t == ts for t, _, _ in ordered) != 1:
            return "ambiguous_opening_time"
        if offer > ask:
            return "offer_above_ask"
        act = ACTIONS[o["status_id"]]
        cp = None
        if act == "counter":
            if len(ordered) < 2:
                return "counter_row_missing"
            rt, _, reply = ordered[1]
            if reply["offr_type_id"] != "2" or (len(ordered) > 2 and ordered[2][0] == rt):
                return "ambiguous_first_seller_counter"
            cp = pos(reply["offr_price"])
            if not offer < cp <= ask:
                return "counter_outside_offer_ask"
        else:
            if len(rows) != 1:
                return "continued_after_terminal_status"
            rt = timestamp(o["response_time"])
        if rt < ts or rt > ts + timedelta(hours=48):
            return "response_outside_48h"
    except (ValueError, TypeError, OverflowError):
        return "invalid_price_or_timestamp"
    return dict(
        item=o["anon_item_id"],
        thread=o["anon_thread_id"],
        seller=o["anon_slr_id"],
        start=start.date().isoformat(),
        opened=ts.isoformat(),
        completed=rt.isoformat(),
        ask=ask,
        offer=offer,
        category=cat,
        action=act,
        counter=cp,
    )


def sample(
    listpath, threadpath, nlist, nthread, size, *, length_study=False, preferred=None, ids_out=None
):
    maximum = 20 if length_study else 10
    minimum = 20 if length_study else 3
    preferred = preferred or {}
    D.mkdir(exist_ok=True)
    listings = {}
    duplicates = set()
    with gzip.open(listpath, "rt") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(itertools.islice(reader, nlist), 1):
            item = r["anon_item_id"]
            if item in listings:
                duplicates.add(item)
            listings[item] = dict(
                zip(
                    ("seller", "us", "revised", "ask", "category", "start"),
                    [
                        r[k]
                        for k in (
                            "anon_slr_id",
                            "slr_us",
                            "bin_rev",
                            "start_price_usd",
                            "meta_categ_id",
                            "auct_start_dt",
                        )
                    ],
                )
            )
        if i != nlist:
            raise ValueError("short listings input")
    flow = Counter()
    reject = Counter()
    rejected_rows = Counter()
    supporting_rows = 0
    groups = defaultdict(list)
    completed_sellers = set()
    prev = None
    with gzip.open(threadpath, "rt") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(itertools.islice(reader, nthread), 1):
            seller = r["anon_slr_id"]
            if seller != prev:
                if seller in completed_sellers:
                    raise ValueError("seller blocks are not contiguous")
                completed_sellers.add(prev)
                prev = seller
            item = r["anon_item_id"]
            if item not in listings:
                flow["no_listing_in_prefix"] += 1
                continue
            if item in duplicates:
                flow["duplicate_listing_id"] += 1
                continue
            groups[(seller, item, r["anon_thread_id"])].append(r)
        if i != nthread:
            raise ValueError("short threads input")
        boundary = prev if next(reader)["anon_slr_id"] == prev else None
    obs = []
    for (s, item, _), rows in groups.items():
        if s == boundary:
            flow["incomplete_last_seller_block"] += len(rows)
            continue
        flow["rows_in_joined_complete_seller_blocks"] += len(rows)
        result = extract_thread(rows, listings[item])
        if isinstance(result, str):
            reject[result] += 1
            rejected_rows[result] += len(rows)
        else:
            obs.append(result)
            supporting_rows += len(rows) - 1
    assert sum(flow.values()) == nthread
    assert (
        sum(rejected_rows.values()) + supporting_rows + len(obs)
        == flow["rows_in_joined_complete_seller_blocks"]
    )
    stage = Counter()
    by_item = defaultdict(list)
    for r in obs:
        if r["completed"] < CUTOFF:
            split = "earlier"
        elif r["start"] >= CUTOFF:
            split = "target"
        else:
            stage["cross_cutoff_listing_or_response"] += 1
            continue
        by_item[r["item"]].append((split, r))
    history = defaultdict(lambda: defaultdict(list))
    target = defaultdict(list)
    for item, choices in by_item.items():
        split, r = min(choices, key=lambda p: rank("listing-thread", p[1]["thread"]))
        stage["extra_negotiations_same_listing"] += len(choices) - 1
        s = r["seller"]
        if int(rank("dev-seller", s), 16) % 5 == 0:
            if split == "earlier":
                stage["development_pre_cutoff"] += 1
            else:
                stage["unused_development_post_cutoff"] += 1
        elif split == "earlier":
            history[r["category"]][s].append(r)
            stage["possible_history"] += 1
        else:
            target[s].append(r)
            stage["possible_target"] += 1

    def close_rows(rows, t):
        return sorted(
            [r for r in rows if t["ask"] / 2 <= r["ask"] <= 2 * t["ask"]],
            key=lambda r: (r["completed"], r["thread"]),
            reverse=True,
        )[:maximum]

    chosen = []
    checks = Counter()
    for s in sorted(target, key=lambda s: (s not in preferred, rank("seller", s))):

        def target_order(r):
            return (
                (r["item"], r["thread"]) != preferred.get(s),
                rank("target", r["thread"], r["item"]),
            )

        for t in sorted(target[s], key=target_order):
            sellers = history[t["category"]]
            own = close_rows(sellers.get(s, ()), t)
            if len(own) < minimum:
                checks["tested_candidate_insufficient_own_history"] += 1
                continue
            matches = []
            for donor, rows in sellers.items():
                if donor == s:
                    continue
                other = close_rows(rows, t)[: len(own)]
                if len(other) < len(own):
                    continue
                # Match the levels of the two sets of ask prices without using any decisions.
                distance = sum(
                    abs(math.log(a / b))
                    for a, b in zip(sorted(r["ask"] for r in own), sorted(r["ask"] for r in other))
                ) / len(own)
                matches.append((distance, rank("donor", s, t["thread"], donor), donor, other))
            if not matches:
                checks["tested_candidate_no_donor"] += 1
                continue
            dist, _, donor, other = min(matches)
            chosen.append((t, own[::-1], other[::-1], donor, dist))
            break
        if len(chosen) == size:
            break
    if not chosen:
        raise ValueError("no eligible targets")
    keys = []
    links = []
    prompts = []
    used = {}
    public_map = []

    def features(r):
        return {f: r[f] for f in ("category", "ask", "offer")}

    def example(r):
        return {**features(r), "action": r["action"], "counter": r["counter"]}

    for i, (t, own, other, donor, dist) in enumerate(chosen, 1):
        cid = ("L" if length_study else "E") + f"{i:03d}"
        keys.append(dict(case=cid, **t))
        assert len(own) == len(other) and minimum <= len(own) <= maximum
        assert all(r["seller"] == t["seller"] for r in own) and all(
            r["seller"] == donor != t["seller"] for r in other
        )
        for h in own + other:
            assert h["completed"] < t["opened"] and h["item"] != t["item"]
            used[h["thread"]] = h
        links.append(
            dict(
                case=cid,
                own=[r["thread"] for r in own],
                matched=[r["thread"] for r in other],
                donor=donor,
                mean_log_price_distance=dist,
            )
        )
        arms = [("own", own), ("matched", other), ("none", [])]
        if length_study:
            arms = [
                ("own3", own[-3:]),
                ("matched3", other[-3:]),
                ("own20", own),
                ("matched20", other),
                ("none", []),
            ]
        for name, history_rows in arms:
            rid = rank("request", cid, name)[:16]
            prompts.append(
                dict(request=rid, target=features(t), prior=[example(r) for r in history_rows])
            )
            public_map.append(dict(request=rid, case=cid, condition=name))
    assert len({t["seller"] for t, _, _, _, _ in chosen}) == len(chosen)
    assert not set(t["item"] for t, _, _, _, _ in chosen) & set(r["item"] for r in used.values())
    rng = random.Random(SEED)
    rng.shuffle(prompts)
    lines("requests.jsonl", prompts)
    lines("answer_key.jsonl", keys)
    lines("assignments.jsonl", public_map)
    lines("history_links.jsonl", links)
    lines("history_records.jsonl", sorted(used.values(), key=lambda r: r["thread"]))
    report = dict(
        seed=SEED,
        cutoff=CUTOFF,
        listing_rows=nlist,
        offer_rows=nthread,
        duplicate_listing_ids=len(duplicates),
        offer_row_flow=flow,
        joined_negotiations=sum(reject.values()) + len(obs),
        negotiation_exclusions=reject,
        raw_rows_in_excluded_negotiations=rejected_rows,
        nonopening_rows_in_eligible_negotiations=supporting_rows,
        eligible_negotiations=len(obs),
        partition=stage,
        candidate_search=checks,
        target_sellers_available=len(target),
        selected=len(chosen),
        history_size_distribution=Counter(len(h) for t, h, _, _, _ in chosen),
    )
    if ids_out is not None:
        ids_out.write_text(
            json.dumps(
                [{k: r[k] for k in ("case", "seller", "item", "thread")} for r in keys], indent=2
            )
            + "\n"
        )
    if length_study:
        report["exact_original_targets_reused"] = sum(
            (r["item"], r["thread"]) == preferred.get(r["seller"]) for r in keys
        )
    write("sample_flow.json", report)
    print(
        json.dumps(
            {
                k: report[k]
                for k in (
                    "selected",
                    "eligible_negotiations",
                    "history_size_distribution",
                    "target_sellers_available",
                )
            }
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("listings")
    p.add_argument("threads")
    p.add_argument("--list-rows", type=int, default=240_000)
    p.add_argument("--thread-rows", type=int, default=2_000_000)
    p.add_argument("--size", type=int, default=100)
    p.add_argument("--output", type=Path)
    p.add_argument("--ids-out", type=Path)
    p.add_argument("--length-study", action="store_true")
    p.add_argument("--preferred-ids", type=Path)
    a = p.parse_args()
    if a.output:
        D = a.output
    preferred = (
        {r["seller"]: (r["item"], r["thread"]) for r in json.loads(a.preferred_ids.read_text())}
        if a.preferred_ids
        else {}
    )
    sample(
        a.listings,
        a.threads,
        a.list_rows,
        a.thread_rows,
        a.size,
        length_study=a.length_study,
        preferred=preferred,
        ids_out=a.ids_out,
    )
