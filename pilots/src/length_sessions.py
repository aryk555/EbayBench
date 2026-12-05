"""Prepare and collect independent 3-versus-20 contexts; only identical same-target no-history runs carry forward."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from predict import MODEL, ROOT, prompt, validate
from sessions import records

STUDY = ROOT / "length_study"


def ids(folder):
    entries = json.loads((folder / "run/target_ids.json").read_text())
    return {r["case"]: (r["seller"], r["item"], r["thread"]) for r in entries}


def index(folder):
    requests = {r["request"]: r for r in records(folder / "data/requests.jsonl")}
    links = records(folder / "data/assignments.jsonl")
    return requests, links


def schedule():
    old_req, old_links = index(ROOT)
    old_ids = ids(ROOT)
    new_ids = ids(STUDY)
    older = {old_ids[r["case"]]: r["request"] for r in old_links if r["condition"] == "none"}
    req, links = index(STUDY)
    order = {rid: i for i, rid in enumerate(req)}
    serial = 0
    for r in sorted(links, key=lambda x: (x["case"], order[x["request"]])):
        reused = older.get(new_ids[r["case"]]) if r["condition"] == "none" else None
        s = prompt(req[r["request"]])
        if reused:
            assert prompt(old_req[reused]) == s
            yield r["request"], None, reused, s
        else:
            serial += 1
            yield r["request"], f"r{serial:03d}", None, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["prepare", "collect"])
    ap.add_argument("--workdir", type=Path, default=Path("work"))
    a = ap.parse_args()
    cards = a.workdir / "cards"
    replies = a.workdir / "replies"
    if a.mode == "prepare":
        cards.mkdir(parents=True, exist_ok=True)
        replies.mkdir(parents=True, exist_ok=True)
        log = []
        for rid, name, old, s in schedule():
            if name:
                (cards / (name + ".txt")).write_text(s)
            log.append(
                dict(
                    request=rid,
                    session=name,
                    reused_request=old,
                    prompt_sha256=hashlib.sha256(s.encode()).hexdigest(),
                )
            )
        (STUDY / "run/schedule.json").write_text(json.dumps(log, indent=2) + "\n")
        print("Fresh calls", sum(bool(r["session"]) for r in log), "total requests", len(log))
        return
    oldpred = {r["request"]: r for r in records(ROOT / "run/predictions.jsonl")}
    outputs = []
    for rid, name, old, s in schedule():
        digest = hashlib.sha256(s.encode()).hexdigest()
        if old:
            original = oldpred[old]
            assert original["prompt_sha256"] == digest
            out = {**original, "request": rid, "reused_request": old}
        else:
            assert (cards / (name + ".txt")).read_text() == s
            path = replies / (name + ".json")
            raw = path.read_text().strip()
            out = dict(
                request=rid,
                session=name,
                model=MODEL,
                reasoning_effort="low",
                raw=raw,
                prediction=validate(raw),
                prompt_sha256=digest,
                utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            )
        outputs.append(out)
    with (STUDY / "run/predictions.jsonl").open("x") as f:
        for r in outputs:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("Collected", len(outputs), "predictions")


if __name__ == "__main__":
    main()
