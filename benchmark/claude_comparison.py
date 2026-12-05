"""Compare Claude and the completed direct-answer panel on identical seller decisions."""
import csv
import json
from pathlib import Path

import numpy as np
from analysis import SellerBootstrap, digest, write_json
import hosted

CLAUDE = "claude-opus-5-5"
ARMS = ("own5","matched5","none")


def verified_rows(folder, kind):
    path = folder/"case_scores.csv"
    meta = json.loads((folder/("audit.json" if kind=="claude" else "source_proof.json")).read_text())
    if digest(path) != meta["outputs" if kind=="claude" else "outputs_sha256"][path.name]:
        raise ValueError("Case-level grades changed.")
    with path.open() as f:
        data = {}
        for row in csv.DictReader(f):
            lookup = data.setdefault(row["model"],{})
            k=(row["case"],row["condition"])
            if k in lookup:
                raise ValueError("Repeated case and condition.")
            lookup[k] = row
    return data


def compare(stage):
    claude = hosted.RUNS/"claude/results"/stage
    if not (claude/"audit.json").is_file():
        return
    corrected = hosted.RUNS/"format-repair/results/direct"
    report = next((f for f in (corrected/("five_direct_"+stage+"_results"),
                               corrected/("modal_only_"+stage+"_results")) if (f/"source_proof.json").exists()),None)
    if report is None: return
    other = verified_rows(report,"modal")
    current = verified_rows(claude,"claude")[CLAUDE]
    cases = sorted(c for c,arm in current if arm=="own5")
    keys = [current[c,"own5"] for c in cases]
    n = len(cases)
    if set(current) != {(c,a) for c in cases for a in ARMS}:
        raise ValueError("Incomplete Claude cohort.")
    sampler=SellerBootstrap(keys,np.ones(n),20000,24306); mask=np.ones(n,dtype=bool)
    def hit(rows,arm): return np.array([int(rows[c,arm]["correct"]) for c in cases])
    values = {}
    for name,rows in other.items():
        if rows.keys() != current.keys(): raise ValueError("Different target roster.")
        for pair,v in rows.items():
            if any(v[k] != current[pair][k] for k in ("request","actual","ask","offer","actual_counter","seller")):
                raise ValueError("The paired human outcomes or prompt IDs differ.")
        own=hit(rows,"own5"); ref=hit(current,"own5")
        values[name]=dict(model_correct=int(own.sum()),claude_correct=int(ref.sum()),
            claude_minus_model_own_accuracy=sampler.estimate(ref-own,mask,len(other)),
            claude_minus_model_seller_gain=sampler.estimate((ref-hit(current,"matched5"))-(own-hit(rows,"matched5")),mask,len(other)))
    dest=hosted.RUNS/"claude/comparisons"/stage;dest.mkdir(parents=True,exist_ok=True)
    write_json(dest/"results.json",dict(offers=n,sellers=len({k["seller"] for k in keys}),comparisons=values,
        claude_audit_sha256=digest(claude/"audit.json"),other_source_sha256=digest(report/"source_proof.json")))
    lines=["# Claude on the original seller benchmark","",f"Same {n} offers and three prompts per offer. "
           "The last two columns compare Claude with the named model in percentage points. "
           "Intervals use 20,000 resamples of whole sellers.","",
           "| Other model | Other correct, own | Claude correct, own | Own accuracy difference (95% CI) | Difference in own-minus-matched advantage (95% CI) |",
           "|---|---:|---:|---:|---:|"]
    for name,v in values.items():
        def fmt(s):
            lo,hi=s["bootstrap_95_pp"];return f'{s["difference_pp"]:+.1f} ({lo:+.1f} to {hi:+.1f})'
        lines.append(f'| {name} | {v["model_correct"]}/{n} | {v["claude_correct"]}/{n} | '
                     f'{fmt(v["claude_minus_model_own_accuracy"])} | {fmt(v["claude_minus_model_seller_gain"])} |')
    lines.extend(["","Claude used low adaptive reasoning and Anthropic's native JSON output. Modal used its qualified direct "
                  "configuration. Codex used isolated sessions. Serving differences limit interpretations of general intelligence.",""])
    (dest/"README.md").write_text("\n".join(lines))


if __name__=="__main__":
    for cohort in ("stage20","deadline"):
        compare(cohort)
