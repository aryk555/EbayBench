"""Secondary hackathon checkpoint on every complete triplet in the first 750 frozen dispatch slots."""
import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import analysis
import hosted
from hosted_diagnostics import produce, appendix
from hosted_brief import publish
from grade_hosted import PROVIDERS

STUDY = hosted.RUNS / "deadline"
FRAME = STUDY / "frame"
BASE = STUDY / "timed750"
TRIO = hosted.RUNS / "format-repair/results/direct/modal_only_deadline_results"
PLAN = BASE / "plan.json"


def read(path):
    return json.loads(path.read_text())


def registration():
    schedule = list(hosted.rows(STUDY / "isolated_schedule.jsonl"))
    selected = {r["request"] for r in schedule[:750]}
    assert len(selected) == 750 and len(schedule) == 1035
    _, arms = analysis.read_assignments(FRAME)
    cases = sorted(c for c, group in arms.items() if set(group.values()) <= selected)
    plan = read(STUDY / "direct_five_deadline_plan.json")
    plan.update(case_ids=cases, requests_per_model=3*len(cases), scope="checkpoint",
                schedule_sha256=analysis.digest(STUDY/"isolated_schedule.jsonl"),
                rule="All three request IDs occur in the original first 750 dispatch slots. No outcome or model answer is used to choose cases.",
                status="Additional deadline checkpoint specified during collection. The original 345-offer comparison remains primary.")
    return plan


def grade():
    plan = read(PLAN)
    if plan != registration():
        raise ValueError("Frozen checkpoint rule or roster changed.")
    _, arms = analysis.read_assignments(FRAME)
    ids = {r for c in plan["case_ids"] for r in arms[c].values()}
    proof = read(TRIO/"source_proof.json")
    schedule = analysis.index(STUDY/"isolated_schedule.jsonl","request")
    dest = BASE/"results"
    if dest.exists():
        return
    with TemporaryDirectory(dir=BASE) as td:
        folder = Path(td)
        logs = {}
        raw = folder/"receipts"
        raw.mkdir()
        for model in plan["models"]:
            name = PROVIDERS[model]
            if model in proof["models"]:
                source = TRIO/"locked_predictions"/(name+".jsonl")
                if analysis.digest(source) != proof["models"][model]["snapshot_sha256"]:
                    raise ValueError("Sealed direct-answer receipt changed.")
            else:
                source = STUDY/"models"/model/"predictions.jsonl"
            seen = set()
            path = raw/(name+".jsonl")
            with source.open("rb") as inp, path.open("wb") as out:
                for line in inp:
                    row = json.loads(line)
                    rid = row["request"]
                    if rid not in ids:
                        continue
                    if rid in seen or row["model"] != model or row["prompt_sha256"] != schedule[rid]["prompt_sha256"]:
                        raise ValueError("Duplicate or mismatched terminal response.")
                    if model not in proof["models"] and (row["session"] != schedule[rid]["session"] or
                            row["interface"] != "Codex isolated respondent"):
                        raise ValueError("Wrong respondent linkage.")
                    seen.add(rid)
                    out.write(line)
            if seen != ids:
                print(f"Awaiting {len(ids-seen)} selected responses from {model}.")
                return
            logs[model] = path
        scored=folder/"scored"
        analysis.score(SimpleNamespace(frame=FRAME, plan=PLAN, output_dir=scored,
                                      log=[m+"="+str(p) for m,p in logs.items()]))
        summary=read(scored/"results.json")
        diag=produce(scored,summary,logs)
        with (scored/"report.md").open("a") as f: f.write(appendix(diag))
        shutil.copyfile(scored/"report.md",scored/"README.md")
        publish(scored,"deadline",diag,configuration="Secondary time-limited checkpoint on complete original dispatch triplets.")
        raw.rename(scored/"receipts")
        for m,p in logs.items():
            assert summary["log_fingerprints"][m][0]["sha256"] == analysis.digest(scored/"receipts"/p.name)
        scored.rename(dest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task",choices=("freeze","grade"))
    args = cli.parse_args()
    if args.task=="freeze":
        BASE.mkdir(exist_ok=True)
        plan = registration()
        if PLAN.exists() and read(PLAN) != plan: raise ValueError("Existing plan differs.")
        if not PLAN.exists(): analysis.write_json(PLAN,plan)
    else:
        grade()
