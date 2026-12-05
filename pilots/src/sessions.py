"""Prepare one blind prompt file per session, and collect isolated sessions' outputs."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from predict import MODEL, ROOT, prompt, validate


def records(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]


def inventory():
    requests = records(ROOT / "data/requests.jsonl")
    order = {r["request"]: i for i, r in enumerate(requests)}
    assignments = records(ROOT / "data/assignments.jsonl")
    assignments.sort(key=lambda r: (r["case"], order[r["request"]]))
    by_id = {r["request"]: r for r in requests}
    for i, r in enumerate(assignments, 1):
        yield f"p{i:03d}", r["request"], prompt(by_id[r["request"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("operation", choices=["prepare", "collect"])
    ap.add_argument("--workdir", type=Path, default=Path("work"))
    ap.add_argument("--output", type=Path, default=ROOT / "run/predictions.jsonl")
    a = ap.parse_args()
    folder = a.workdir / "blind"
    rawdir = a.workdir / "raw"
    if a.operation == "prepare":
        folder.mkdir(parents=True, exist_ok=True)
        rawdir.mkdir(parents=True, exist_ok=True)
        for name, rid, text in inventory():
            (folder / (name + ".txt")).write_text(text)
        return
    results = []
    for name, rid, text in inventory():
        if (folder / (name + ".txt")).read_text() != text:
            raise ValueError("changed prompt " + name)
        path = rawdir / (name + ".json")
        raw = path.read_text().strip()
        results.append(
            dict(
                request=rid,
                session=name,
                model=MODEL,
                reasoning_effort="low",
                raw=raw,
                prediction=validate(raw),
                prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),
                utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            )
        )
    with a.output.open("x") as f:
        for r in results:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print(
        f"{len(results)} validated predictions. Log SHA-256 {hashlib.sha256(a.output.read_bytes()).hexdigest()}"
    )


if __name__ == "__main__":
    main()
