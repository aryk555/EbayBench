"""Run a paired Modal history-length experiment using only frozen 20-example cards."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json

import format_lane
import hosted
from infer import packed, sha
from predict import prompt, validate

BASE = format_lane.BASE / "history-length"
FRAME = hosted.RUNS / "expanded/frame"
LENGTHS = (5, 10, 15, 20)
SOURCES = ("own", "matched")


def design():
    manifest = json.loads((FRAME / "manifest.json").read_text())
    for file in ("requests.jsonl", "assignments.jsonl", "history_links.jsonl", "history_records.jsonl"):
        if hosted.digest(FRAME / file) != manifest["frozen_sha256"][file]:
            raise ValueError("Frozen input changed: " + file)
    cards = {r["request"]: r for r in hosted.rows(FRAME / "requests.jsonl")}
    assignments = {(r["case"], r["condition"]): r for r in hosted.rows(FRAME / "assignments.jsonl")}
    owners = {r["thread"]: r["seller"] for r in hosted.rows(FRAME / "history_records.jsonl")}
    pool = defaultdict(list)
    for link in hosted.rows(FRAME / "history_links.jsonl"):
        if len(link["own"]) != 20:
            continue
        owner, = {owners[t] for t in link["own"]}
        if {owners[t] for t in link["matched"]} != {link["donor"]} or owner == link["donor"]:
            raise ValueError("Wrong comparison seller.")
        pool[owner].append(link["case"])
    if len(pool) != 67 or Counter(map(len, pool.values())) != {3: 67}:
        raise ValueError("Expected three offers for each of 67 sellers.")
    rank = lambda text: sha("history-length-v1/24306/" + text)
    order = sorted(pool, key=rank)
    # Benchmarks every selected seller. Only the order of scheduled checkpoints is randomized.
    batches = []
    for i in range(0, len(order), 5):
        batch = []
        for seller in order[i:i+5]:
            for case in sorted(pool[seller]):
                for source in SOURCES:
                    long = cards[assignments[case, source + "20"]["request"]]
                    short = cards[assignments[case, source + "5"]["request"]]
                    if len(long["prior"]) != 20 or long["prior"][-5:] != short["prior"] or short["target"] != long["target"]:
                        raise ValueError("Five- and twenty-example cards must be nested.")
                    for n in LENGTHS:
                        rid = sha("length-v1/" + case + "/" + source + "/" + str(n))[:24]
                        card = dict(request=rid, prior=long["prior"][-n:], target=long["target"])
                        batch.append((card, dict(request=rid, case=case, seller=seller, source=source, n=n,
                                                 prompt_sha256=sha(prompt(card)))))
        batches.append(sorted(batch, key=lambda x: rank(x[0]["request"])))
    return batches


def plan(batches):
    records = [a for batch in batches for _, a in batch]
    return dict(version=1, seed=24306, models=list(format_lane.DIRECT_MODELS), separate_glm="reasoning if development-qualified",
                lengths=list(LENGTHS), cases=len({r["case"] for r in records}), sellers=len({r["seller"] for r in records}),
                calls_per_model=len(records), paired_checkpoint_sellers=[10, 67], settings={k: list(v) for k, v in format_lane.OPTIONS.items()},
                roster_sha256=sha(packed(records)), frame_request_sha256=hosted.digest(FRAME/"requests.jsonl"),
                primary="Original 5-example trial unchanged. This supplemental experiment was requested after the pilot.",
                contrasts="Real minus matched at each length, and its paired change versus five. Resample 67 whole sellers.",
                inputs="A separate fresh call at every length, including five and twenty. Same offers and donor at all lengths. No target labels used to select or generate cards.")


def qualified(provider):
    if provider in format_lane.DIRECT_MODELS:
        if format_lane.selected("direct3") != "direct":
            raise ValueError("The common direct panel has not qualified.")
        return "direct"
    if format_lane.selected() != "reasoning":
        raise ValueError("A common reasoning protocol has not qualified for GLM.")
    return "reasoning"


def run(provider, jobs, batches, start, stop):
    profile = qualified(provider)
    for i in range(start, min(stop, len(batches))):
        cards = [c for c, _ in batches[i]]
        output = BASE / "predictions" / profile / provider / f"batch-{i:02d}"
        if format_lane.evaluate(provider, profile, cards, output, jobs):
            raise RuntimeError("Incomplete model requests. Existing first responses are retained.")
        if not (output / "predictions.jsonl").is_file():
            raise ValueError("Missing response archive.")


def score(provider, batches, deep, *, base=BASE, profile=None, config=None):
    import numpy as np
    from analysis import SellerBootstrap
    from grade_hosted import check_http_receipt
    profile = profile or qualified(provider)
    model, endpoint = hosted.model_info(provider)
    mode, cap = config or format_lane.OPTIONS[profile]
    locked = []
    for i, batch in enumerate(batches if deep else batches[:2]):
        folder = base / "predictions" / profile / provider / f"batch-{i:02d}"
        cards = [c for c, _ in batch]
        if hosted.recorded(folder, cards, model, endpoint, cap, mode) != len(cards):
            return False
        config = json.loads((folder / "settings.json").read_text())
        envelopes = {r["request"]: r for r in hosted.rows(folder / "predictions.jsonl")}
        for card, assignment in batch:
            raw = envelopes[card["request"]]
            if not isinstance(raw.get('http'), int) or not 200 <= raw['http'] < 300 or raw.get('returned_model') not in (None, model, model.rsplit('/', 1)[-1]):
                raise ValueError('Invalid HTTP status or model identity in history study.')
            check_http_receipt(raw, config, prompt(card))
            action = validate(raw["raw"])["action"] if raw["kind"] == "valid" else "invalid"
            locked.append((assignment, action))
    # Only after the complete checkpoint was verified and locked, open its outcome file.
    if hosted.digest(FRAME/"answer_key.jsonl") != json.loads((FRAME/"manifest.json").read_text())["frozen_sha256"]["answer_key.jsonl"]:
        raise ValueError("Target key changed.")
    key = {r["case"]:r for r in hosted.rows(FRAME / "answer_key.jsonl")}
    case_ids = sorted({r["case"] for r, _ in locked})
    a = {(r["case"],r["source"],r["n"]): action for r,action in locked}
    if len(a) != len(case_ids)*8 or any(key[r["case"]]["seller"] != r["seller"] for r,_ in locked):
        raise ValueError("Expected all eight predictions per fixed offer.")
    keys = [key[c] for c in case_ids]
    sampler = SellerBootstrap(keys, np.ones(len(keys)), 20000, 24306)
    mask = np.ones(len(keys), dtype=bool)
    metrics = {}
    for n in LENGTHS:
        hits = {}
        rec = {}
        for source in SOURCES:
            predictions = [a[c,source,n] for c in case_ids]
            hits[source] = np.array([int(p == key[c]["action"]) for c,p in zip(case_ids,predictions)])
            rec[source] = dict(correct=int(hits[source].sum()),valid=sum(p!="invalid" for p in predictions))
        gain = hits["own"] - hits["matched"]
        if n==5:
            base_gain=gain
            base_own=hits["own"]
        metrics[n]=dict(**rec, seller_gain=sampler.estimate(gain,mask),
                        own_change_vs_five=sampler.estimate(hits["own"]-base_own,mask,3),
                        gain_change_vs_five=sampler.estimate(gain-base_gain,mask,3))
    sellers=len({k["seller"] for k in keys})
    out=base/"results"/profile/provider/f"{sellers}-sellers"
    hosted.save(out/"results.json",dict(model=model,profile=profile,offers=len(keys),sellers=sellers,
        predictions=len(locked),actual=dict(Counter(k["action"] for k in keys)),lengths=metrics,
        raw_receipts_sha256=[hosted.digest(base/"predictions"/profile/provider/f"batch-{i:02d}"/"predictions.jsonl") for i in range(len(batches) if deep else 2)]))
    table=["# How much does longer seller history help?", "", f"{model} | {len(keys)} offers from {sellers} sellers | {profile} serving configuration.",
           "", "| Examples | Correct, own | Correct, matched | Own advantage (pp) | Change in advantage vs 5 (95% seller interval, pp) |",
           "|---:|---:|---:|---:|---:|"]
    for n,r in metrics.items():
        d=r["gain_change_vs_five"]; lo,hi=d["bootstrap_95_pp"]
        table.append(f'| {n} | {r["own"]["correct"]}/{len(keys)} | {r["matched"]["correct"]}/{len(keys)} | {r["seller_gain"]["difference_pp"]:+.1f} | {d["difference_pp"]:+.1f} ({lo:+.1f} to {hi:+.1f}) |')
    (out/"README.md").write_text("\n".join(table)+"\n")
    return True


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("task",choices=["freeze","run","score"]);p.add_argument("--provider",choices=format_lane.MODELS);p.add_argument("--jobs",type=int,default=2)
    p.add_argument("--start",type=int,default=0);p.add_argument("--stop",type=int,default=14)
    args=p.parse_args(); batches=design(); frozen=plan(batches); path=BASE/"plan.json"
    if args.task=="freeze":
        if path.exists() and json.loads(path.read_text()) != frozen:
            raise ValueError("Expected a new version name for changed design.")
        hosted.save(path,frozen)
    elif json.loads(path.read_text())!=frozen:
        raise ValueError("The length assignments do not match the published plan.")
    elif not args.provider:
        p.error("--provider is required")
    elif args.task=="run":
        run(args.provider,args.jobs,batches,args.start,args.stop)
    else:
        score(args.provider,batches,False);score(args.provider,batches,True)


if __name__ == "__main__":
    main()
