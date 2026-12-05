"""Rebuild Claude scores offline from the sealed native replies and registered settings."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import analysis
import claude_eval as claude
from infer import packed, sha
from predict import prompt


def verify(stage):
    report = claude.BASE/"results"/stage
    audit = claude.load(report/"audit.json")
    raw_file = report/"predictions.jsonl"
    plan = claude.BASE/(stage+"-plan.json")
    for filename, expected in audit["outputs"].items():
        if analysis.digest(report/filename) != expected:
            raise ValueError("Published output hash mismatch: "+filename)
    if (analysis.digest(plan) != audit["plan_sha256"] or
            analysis.digest(claude.FRAME/"requests.jsonl") != audit["inputs"]):
        raise ValueError("Frozen model input or plan changed.")
    records = analysis.index(raw_file, "request")
    verified = set()
    with TemporaryDirectory() as td:
        folder = Path(td)
        settings = claude.load(claude.BASE/"dev/settings.json")
        for batch, cards in claude.stages():
            if stage == "stage20" and not batch.startswith("stage20-"):
                continue
            for i in range(0,len(cards),10):
                group = cards[i:i+10]
                hashes = [(c["request"], sha(prompt(c))) for c in group]
                config = dict(settings, request_count=len(group), prompt_set_sha256=sha(packed(hashes)),
                              max_attempts_per_invocation=1)
                analysis.write_json(folder/"settings.json",config)
                (folder/"predictions.jsonl").write_text("".join(packed(records[k])+"\n" for k,_ in hashes))
                completed=claude.replay(folder,group)
                if verified.intersection(completed):
                    raise ValueError("Duplicate registered request.")
                verified.update(completed)
        if verified != set(records) or len(verified) != audit["records"]:
            raise ValueError("Sealed Claude requests are incomplete.")
        scores = folder/"scores"
        analysis.score(SimpleNamespace(frame=claude.FRAME, plan=plan,
                                       log=[claude.MODEL+"="+str(raw_file)],output_dir=scores))
        for name in ("case_scores.csv","results.json"):
            if analysis.digest(scores/name) != audit["outputs"][name]:
                raise ValueError("Recomputed scores disagree with the original: "+name)
    print(f"Matched {len(verified)} native responses, case scores and exact numerical report.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("stage20","deadline"))
    verify(parser.parse_args().stage)
