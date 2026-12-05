"""Construct and freeze time-separated eBay seller cohorts from the public NBER files."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import closing
from functools import lru_cache
import csv
import gzip
import hashlib
from itertools import groupby, islice
import json
import math
import os
from pathlib import Path
import random
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pilots/src"))
from build import CUTOFF, SEED, extract_thread, rank
from predict import prompt

HISTORY_LENGTHS = (5, 20)
COLUMNS = (
    "item",
    "thread",
    "seller",
    "start",
    "opened",
    "completed",
    "ask",
    "offer",
    "category",
    "action",
    "counter",
)
LIST_COLS = (
    "anon_item_id",
    "anon_slr_id",
    "slr_us",
    "bin_rev",
    "start_price_usd",
    "meta_categ_id",
    "auct_start_dt",
)


def jtext(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def hashfile(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 << 20), b""):
            h.update(block)
    return h.hexdigest()


def json_rows(path):
    with path.open() as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def pilot_sellers():
    people = set()
    for directory in (ROOT / "pilots/data", ROOT / "pilots/length_study/data"):
        for file in ("answer_key.jsonl", "history_records.jsonl"):
            people.update(r["seller"] for r in json_rows(directory / file))
    return people


@lru_cache(maxsize=100000)
def seller_role(seller):
    if int(rank("dev-seller", seller), 16) % 5 == 0:
        return "dev_donor" if int(rank("full-dev-donor", seller), 16) % 3 == 0 else "dev"
    return "donor" if int(rank("full-donor", seller), 16) % 4 == 0 else "test"


def selected_seller(seller, modulus):
    return modulus == 1 or int(rank("full-archive-seller-frame", seller), 16) % modulus == 0


def progress(s):
    print(datetime.now(timezone.utc).isoformat(), s, flush=True)


def index_source(args):
    cache = Path(args.cache)
    cache.parent.mkdir(parents=True, exist_ok=True)
    paths = [Path(args.listings).resolve(), Path(args.threads).resolve()]
    source = dict(
        files=[dict(name=p.name, bytes=p.stat().st_size, sha256=hashfile(p)) for p in paths],
        listing_limit=args.listings_limit,
        thread_limit=args.threads_limit,
        seller_modulus=args.seller_modulus,
    )
    if cache.exists():
        with closing(sqlite3.connect(cache)) as db:
            row = db.execute("select value from meta where name='ingest'").fetchone()
            if row and json.loads(row[0])["source"] == source:
                return json.loads(row[0])
        raise ValueError(f"Existing cache has other sources or is incomplete: {cache}")
    temp = cache.with_suffix(f".{os.getpid()}.building.sqlite")
    excluded = pilot_sellers()
    flow = Counter()
    reasons, raw_reasons = Counter(), Counter()
    with closing(sqlite3.connect(temp)) as db:
        db.executescript(
            """
        pragma journal_mode=OFF; pragma synchronous=OFF; pragma temp_store=FILE;
        create table listings (item integer primary key, seller text, us text, revised text, ask text, category text, start text, duplicate integer default 0);
        create table obs (seller text, item text, thread text, start text, opened text, completed text, ask real, offer real, category text, action text, counter real, split text, role text, primary key(seller,item)) without rowid;
        create table meta (name text primary key, value text);
        """
        )
        sql = "insert into listings(item,seller,us,revised,ask,category,start) values (?,?,?,?,?,?,?) on conflict(item) do update set duplicate=1"
        with gzip.open(paths[0], "rt", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            indices = [header.index(x) for x in LIST_COLS]
            source_rows = islice(reader, args.listings_limit) if args.listings_limit else reader
            for batch_no in range(10**9):
                batch = list(islice(source_rows, 30000))
                if not batch:
                    break
                flow["listing_rows_scanned"] += len(batch)
                rows = [
                    tuple(r[i] for i in indices)
                    for r in batch
                    if selected_seller(r[indices[1]], args.seller_modulus)
                ]
                db.executemany(sql, rows)
                if batch_no and batch_no % 200 == 0:
                    progress(f"Scanned {flow['listing_rows_scanned']:,} listings")
        if args.listings_limit and flow["listing_rows_scanned"] != args.listings_limit:
            raise ValueError("Short listing archive")
        db.commit()
        progress(f"Indexed {flow['listing_rows_scanned']:,} listing rows")

        def process(seller, block):
            names = list({r["anon_item_id"] for r in block})
            look = {}
            for i in range(0, len(names), 700):
                keys = names[i : i + 700]
                for row in db.execute(
                    f"select * from listings where item in ({','.join('?' for _ in keys)})", keys
                ):
                    look[str(row[0])] = dict(
                        zip(
                            ("seller", "us", "revised", "ask", "category", "start", "duplicate"),
                            row[1:],
                        )
                    )
            groups = defaultdict(list)
            for r in block:
                item = r["anon_item_id"]
                if item not in look:
                    flow["unjoined_event_rows"] += 1
                    continue
                if look[item]["duplicate"]:
                    flow["duplicate_listing_event_rows"] += 1
                    continue
                groups[(item, r["anon_thread_id"])].append(r)
            by_item = {}
            for (item, thread), rows in groups.items():
                flow["joined_negotiations"] += 1
                flow["joined_events"] += len(rows)
                got = extract_thread(rows, look[item])
                if isinstance(got, str):
                    reasons[got] += 1
                    raw_reasons[got] += len(rows)
                    continue
                flow["eligible_manual_negotiations"] += 1
                if got["completed"] < CUTOFF:
                    split = "history"
                elif got["start"] >= CUTOFF:
                    split = "target"
                else:
                    flow["cross_cutoff"] += 1
                    continue
                priority = rank("listing-thread", thread)
                if item in by_item:
                    flow["extra_same_listing"] += 1
                if item not in by_item or priority < by_item[item][0]:
                    by_item[item] = (priority, got, split)
            if seller in excluded:
                flow["pilot_seller_listings_excluded"] += len(by_item)
                return
            role = seller_role(seller)
            for _, obs, split in by_item.values():
                flow[f"{role}_{split}_listings"] += 1
                vals = [
                    obs[k]
                    for k in (
                        "seller",
                        "item",
                        "thread",
                        "start",
                        "opened",
                        "completed",
                        "ask",
                        "offer",
                        "category",
                        "action",
                        "counter",
                    )
                ]
                db.execute("insert into obs values (?,?,?,?,?,?,?,?,?,?,?,?,?)", (*vals, split, role))

        with gzip.open(paths[1], "rt", newline="") as f:
            reader = csv.DictReader(f)
            rows = islice(reader, args.threads_limit) if args.threads_limit else reader
            seen = set()
            last = None
            last_rows = None
            last_n = 0
            for seller, items in groupby(rows, key=lambda r: r["anon_slr_id"]):
                if last is not None and last_rows is not None:
                    process(last, last_rows)
                if seller in seen:
                    raise ValueError("Noncontiguous seller blocks in input")
                seen.add(seller)
                if selected_seller(seller, args.seller_modulus):
                    last_rows = list(items)
                    last_n = len(last_rows)
                else:
                    last_rows = None
                    last_n = sum(1 for _ in items)
                    flow["seller_hash_excluded_event_rows"] += last_n
                last = seller
                flow["event_rows_scanned"] += last_n
                if len(seen) % 100000 == 0:
                    db.commit()
                    progress(f"Scanned {flow['event_rows_scanned']:,} events")
            extra = next(reader, None) if args.threads_limit else None
            if last_rows is not None:
                if extra and extra["anon_slr_id"] == last:
                    flow["boundary_seller_events_excluded"] += last_n
                else:
                    process(last, last_rows)
        if args.threads_limit and flow["event_rows_scanned"] != args.threads_limit:
            raise ValueError("Short event archive")
        assert flow["joined_negotiations"] == flow["eligible_manual_negotiations"] + sum(
            reasons.values()
        )
        assert flow["event_rows_scanned"] == sum(
            flow[k]
            for k in (
                "joined_events",
                "unjoined_event_rows",
                "duplicate_listing_event_rows",
                "boundary_seller_events_excluded",
                "seller_hash_excluded_event_rows",
            )
        )
        meta = dict(
            source=source,
            flow=dict(flow),
            first_applicable_exclusion=dict(reasons),
            event_rows_in_excluded_negotiations=dict(raw_reasons),
            excluded_prior_sellers=len(excluded),
        )
        db.execute("insert into meta values ('ingest',?)", (jtext(meta),))
        db.execute("create index obs_role on obs(role,seller,split)")
        db.commit()
    temp.replace(cache)
    progress(f"Normalized {flow['eligible_manual_negotiations']:,} eligible manual negotiations")
    return meta


class Ranges:
    """Union of inclusive asking-price intervals on which at least k past items qualify."""

    def __init__(self, spans):
        merged = []
        for lo, hi in sorted(spans):
            if lo > hi:
                continue
            if merged and lo <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
            else:
                merged.append((lo, hi))
        self.spans = merged
        self.starts = [a for a, b in merged]

    def contains(self, price):
        i = bisect_right(self.starts, price) - 1
        return i >= 0 and price <= self.spans[i][1]


def windows(asks, k):
    asks = sorted(asks)
    return Ranges((asks[i + k - 1] / 2, asks[i] * 2) for i in range(len(asks) - k + 1))


class Donors:
    def __init__(self, db, role):
        self.db = db
        self.role = role
        self.index = defaultdict(dict)
        self.available = {}
        q = "select seller,category,ask from obs where role=? and split='history' order by seller"
        for donor, rows in groupby(db.execute(q, (role,)), key=lambda r: r[0]):
            cat = defaultdict(list)
            for _, c, a in rows:
                cat[c].append(a)
            for c, asks in cat.items():
                for k in HISTORY_LENGTHS:
                    span = windows(asks, k)
                    if span.spans:
                        self.index[c, k][donor] = span
        for key, by_donor in self.index.items():
            self.available[key] = Ranges(s for ranges in by_donor.values() for s in ranges.spans)
        self.ordered = {
            key: sorted(rows, key=lambda s: rank("full-donor-shortlist", key[0], s))
            for key, rows in self.index.items()
        }

    def eligible(self, cat, price, k):
        return (cat, k) in self.available and self.available[cat, k].contains(price)

    @lru_cache(maxsize=20000)
    def history(self, seller, category):
        q = "select * from obs where seller=? and split='history' and category=? order by completed,thread"
        return [dict(r) for r in self.db.execute(q, (seller, category))]

    def match(self, own, t, k):
        category = t["category"]
        price = t["ask"]
        look = self.index[category, k]
        eligible = (s for s in self.ordered[category, k] if look[s].contains(price))
        best = None
        own_asks = sorted(math.log(r["ask"]) for r in own)
        own_fractions = sorted(r["offer"] / r["ask"] for r in own)
        for s in islice(eligible, 64):
            rows = [r for r in self.history(s, category) if price / 2 <= r["ask"] <= price * 2][-k:]
            assert len(rows) == k
            asks = sorted(math.log(r["ask"]) for r in rows)
            fracs = sorted(r["offer"] / r["ask"] for r in rows)
            price_dist = sum(abs(a - b) for a, b in zip(asks, own_asks)) / k
            fraction_dist = sum(abs(a - b) for a, b in zip(fracs, own_fractions)) / k
            key = (price_dist + fraction_dist, rank("full-donor-tie", t["seller"], t["item"], s))
            if best is None or key < best[0]:
                best = (key, s, rows, price_dist, fraction_dist)
        assert best
        return best[1:]


def select_people(db, role, donors, excluded):
    required = 3 if role == "test" else 1
    groups = defaultdict(list)
    q = "select seller,item,thread,category,ask,split from obs where role=? order by seller"
    for s, rows in groupby(db.execute(q, (role,)), key=lambda r: r[0]):
        if s in excluded:
            continue
        history = defaultdict(list)
        targets = []
        for _, item, thread, c, a, split in rows:
            if split == "history":
                history[c].append(a)
            else:
                targets.append((rank("target", thread, item), item, c, a))
        if len(targets) < required:
            continue
        own = {
            (c, k): windows(asks, k)
            for c, asks in history.items()
            for k in HISTORY_LENGTHS
            if len(asks) >= k
        }
        chosen = []
        for _, item, c, a in sorted(targets):
            if (c, 5) not in own or not own[c, 5].contains(a) or not donors.eligible(c, a, 5):
                continue
            deep = (c, 20) in own and own[c, 20].contains(a) and donors.eligible(c, a, 20)
            chosen.append((item, deep))
            if len(chosen) == required:
                break
        if len(chosen) != required:
            continue
        label = "deep" if all(d for _, d in chosen) else "standard"
        groups[label].append((s, [i for i, _ in chosen]))
    for pool in groups.values():
        pool.sort(key=lambda p: rank("full-select", role, p[0]))
    return groups


def features(r):
    return {k: r[k] for k in ("category", "ask", "offer")}


def freeze(db, directory, role, groups, donors, ingest, args, exclusion):
    if directory.exists():
        raise FileExistsError(f"Frozen directory already exists: {directory}")
    directory.parent.mkdir(parents=True, exist_ok=True)
    caps = (
        {"standard": args.standard, "deep": args.deep}
        if role == "test"
        else {"standard": args.dev, "deep": args.dev}
    )
    selected = {k: groups.get(k, [])[:cap] for k, cap in caps.items()}
    if (
        args.kind == "full"
        and role == "test"
        and any(len(selected[k]) != cap for k, cap in caps.items())
    ):
        raise ValueError(
            f"Full sample shortfall: requested {caps}; available "
            + str({k: len(groups.get(k, [])) for k in caps})
        )
    requests = []
    assignments = []
    keys = []
    links = []
    histories = {}
    targets = set()
    people = set()
    for label, pool in selected.items():
        for seller, items in pool:
            people.add(seller)
            for item in items:
                t = dict(
                    db.execute("select * from obs where seller=? and item=?", (seller, item)).fetchone()
                )
                cid = rank("full-case", args.kind, role, seller, item, t["thread"])[:18]
                k = 20 if label == "deep" else 5
                own = [
                    r
                    for r in donors.history(seller, t["category"])
                    if t["ask"] / 2 <= r["ask"] <= 2 * t["ask"]
                ][-k:]
                donor, other, dp, dr = donors.match(own, t, k)
                assert (
                    seller != donor
                    and len(own) == len(other) == k
                    and len({r["item"] for r in own + other}) == 2 * k
                )
                assert all(
                    r["completed"] < CUTOFF <= t["start"] <= t["opened"] and r["item"] != item
                    for r in own + other
                )
                targets.add(item)
                for h in own + other:
                    histories[(h["seller"], h["item"], h["thread"])] = {v: h[v] for v in COLUMNS}
                keys.append(
                    dict(
                        case=cid,
                        **{v: t[v] for v in COLUMNS},
                        stratum=label,
                        weight=len(groups[label]) / len(pool),
                    )
                )
                links.append(
                    dict(
                        case=cid,
                        donor=donor,
                        own=[r["thread"] for r in own],
                        matched=[r["thread"] for r in other],
                        log_ask_distance=dp,
                        offer_ask_ratio_distance=dr,
                    )
                )
                if args.kind == "full":
                    links[-1].update(
                        own_items=[r["item"] for r in own], matched_items=[r["item"] for r in other]
                    )
                arms = [("none", []), ("own5", own[-5:]), ("matched5", other[-5:])]
                if k == 20:
                    arms += [("own20", own), ("matched20", other)]
                for arm, rows in arms:
                    rid = rank("full-request", cid, arm)[:24]
                    job = dict(
                        request=rid,
                        target=features(t),
                        prior=[
                            dict(**features(r), action=r["action"], counter=r["counter"]) for r in rows
                        ],
                    )
                    requests.append(job)
                    assignments.append(
                        dict(
                            request=rid,
                            case=cid,
                            condition=arm,
                            prompt_sha256=hashlib.sha256(prompt(job).encode()).hexdigest(),
                        )
                    )
    assert targets.isdisjoint({r["item"] for r in histories.values()})
    assert len(requests) == len({r["request"] for r in requests}) and len(keys) == len(targets)
    random.Random(SEED).shuffle(requests)
    temp = Path(tempfile.mkdtemp(prefix=directory.name + ".building-", dir=directory.parent))
    files = {
        "requests.jsonl": requests,
        "assignments.jsonl": assignments,
        "answer_key.jsonl": keys,
        "history_links.jsonl": links,
        "history_records.jsonl": sorted(
            histories.values(), key=lambda r: (r["seller"], r["item"], r["thread"])
        ),
    }
    for n, rows in files.items():
        with (temp / n).open("w") as f:
            for r in rows:
                f.write(jtext(r) + "\n")
    manifest = dict(
        run_kind=args.kind,
        split=role,
        source=ingest["source"],
        source_flow=ingest["flow"],
        exclusion_counts=ingest["first_applicable_exclusion"],
        rows_in_excluded_negotiations=ingest["event_rows_in_excluded_negotiations"],
        previous_pilot_sellers_excluded=ingest["excluded_prior_sellers"],
        eligible_by_stratum={k: len(groups.get(k, [])) for k in caps},
        selected_by_stratum={k: len(v) for k, v in selected.items()},
        sellers=len(people),
        offers=len(keys),
        requests=len(requests),
        condition_counts=Counter(a["condition"] for a in assignments),
        seed=SEED,
        cutoff=CUTOFF,
        source_code_sha256=hashfile(Path(__file__)),
        frozen_sha256={n: hashfile(temp / n) for n in files},
        matching="Separate donor seller pool, up to first 64 price-eligible donors by fixed category/seed priority. Minimize the sum of two mean absolute quantile distances: log asking price and buyer offer divided by ask. Chronological most recent k; latest 5 nested in 20.",
        frozen_utc=datetime.now(timezone.utc).isoformat(),
    )
    if exclusion:
        manifest["additional_prior_test_seller_exclusions"] = exclusion
    (temp / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    temp.rename(directory)
    progress(
        f"FROZEN {directory}: {len(people)} sellers, {len(keys)} target offers, {len(requests)} conditions, strata {manifest['selected_by_stratum']}"
    )
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listings", required=True)
    parser.add_argument("--threads", required=True)
    parser.add_argument("--cache", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--listings-limit", type=int)
    parser.add_argument("--threads-limit", type=int)
    parser.add_argument("--seller-modulus", type=int, default=1)
    parser.add_argument("--kind", choices=("full", "deadline", "expanded"), required=True)
    parser.add_argument(
        "--exclude-previous-frame",
        type=Path,
        action="append",
        default=[],
        help="Frozen prior test frame directory; exclude its test sellers. Repeat for additional prior frames.",
    )
    parser.add_argument("--standard", type=int, default=1500)
    parser.add_argument("--deep", type=int, default=500)
    parser.add_argument(
        "--dev",
        type=int,
        default=50,
        help="Maximum development sellers per stratum; one target per seller",
    )
    args = parser.parse_args()
    if args.seller_modulus < 1 or args.standard < 1 or args.deep < 0 or args.dev < 1:
        parser.error("Invalid counts")
    if args.kind == "full" and (
        args.listings_limit or args.threads_limit or args.standard != 1500 or args.deep != 500
    ):
        parser.error("The registered full run uses complete source archives and a 1,500/500 sample.")
    if args.kind in ("expanded", "full") and not args.exclude_previous_frame:
        parser.error("Expanded and full confirmatory runs must exclude previous deadline test sellers.")
    excluded = set()
    exclusion = []
    for previous in args.exclude_previous_frame:
        manifest = json.loads((previous / "manifest.json").read_text())
        key = previous / "answer_key.jsonl"
        digest = hashfile(key)
        if manifest["split"] != "test" or digest != manifest["frozen_sha256"][key.name]:
            raise ValueError(f"Previous test frame failed integrity verification: {previous}")
        people = {r["seller"] for r in json_rows(key)}
        if any(seller_role(s) != "test" for s in people):
            raise ValueError(
                "Previous frame has conflicting seller roles; this program uses fixed split assignments."
            )
        excluded.update(people)
        exclusion.append(dict(kind=manifest["run_kind"], answer_key_sha256=digest, sellers=len(people)))
    ingest = index_source(args)
    if args.kind == "full" and ingest["flow"]["listing_rows_scanned"] < 88000000:
        raise ValueError(
            "Listings input is shorter than the documented release. Use --kind deadline for a prefix."
        )
    with closing(sqlite3.connect(args.cache)) as db:
        db.row_factory = sqlite3.Row
        for role, dr, folder in [("dev", "dev_donor", "development"), ("test", "donor", "frame")]:
            destination = args.output / folder
            if destination.exists():
                m = json.loads((destination / "manifest.json").read_text())
                if (
                    m["source"] != ingest["source"]
                    or m["run_kind"] != args.kind
                    or m["source_code_sha256"] != hashfile(Path(__file__))
                    or m.get("additional_prior_test_seller_exclusions", []) != exclusion
                ):
                    raise ValueError(f"Refusing to mix with another freeze at {destination}")
                for n, h in m["frozen_sha256"].items():
                    assert hashfile(destination / n) == h
                continue
            donors = Donors(db, dr)
            groups = select_people(db, role, donors, excluded)
            freeze(db, destination, role, groups, donors, ingest, args, exclusion)


if __name__ == "__main__":
    main()
