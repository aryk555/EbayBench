"""Summarize the independent, fixed 978-seller replication from verified provider results."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

import analysis
import hosted

BASE = hosted.RUNS/"format-repair/results/direct"
OUT = hosted.RUNS/"original-five/replication"
LABELS = {"deepseek":"DeepSeek Flash","qwen":"Qwen 3.8","kimi":"Kimi K3.1 Pro"}

def build(source=BASE):
    models={};provenance={};anchor=None
    for provider,label in LABELS.items():
        folder=source/(provider+"_expanded_results")
        proof_file=folder/"source_proof.json"
        if not all((folder/n).is_file() for n in ("source_proof.json","results.json","case_scores.csv","output_diagnostics.json")):
            return None
        proof=json.loads(proof_file.read_text())
        for f in ("results.json","case_scores.csv","output_diagnostics.json"):
            if analysis.digest(folder/f)!=proof["outputs_sha256"][f]:raise ValueError("Changed replication file "+f)
        full=json.loads((folder/"results.json").read_text()); model,stats=next(iter(full["models"].items()))
        diag=json.loads((folder/"output_diagnostics.json").read_text())["models"][model]
        with (folder/"case_scores.csv").open() as f:
            rows=sorted(csv.DictReader(f),key=lambda r:(r["case"],r["condition"]))
        roster=[tuple(r[k] for k in ("case","condition","seller","request","actual","ask","offer","actual_counter")) for r in rows]
        if anchor is None:anchor=roster
        if roster!=anchor or len(rows)!=9204:raise ValueError("Different registered replication cases or arms.")
        sample=[r for r in rows if r["condition"]=="own5"]
        if len(sample)!=2934 or len({r["seller"] for r in sample})!=978:raise ValueError("Bad 978-seller sample.")
        accept=np.array([int(r["actual"]=="accept") for r in sample])
        hit=np.array([int(r["correct"]) for r in sample])
        bs=analysis.SellerBootstrap(sample,np.ones(len(sample)),20000,24306)
        constant=bs.estimate(hit-accept,np.ones(len(sample),dtype=bool))
        models[model]=dict(name=label,actions={k:stats["arms"][k]["correct"] for k in ("own5","matched5","none","own20","matched20")},
                           gain=stats["paired"]["own5_minus_matched5"],own_minus_none=stats["paired"]["own5_minus_none"],
                           own_minus_always_accept=constant,non_accepts_correct=int(np.sum((hit==1)&(accept==0))),
                           accepts_missed=int(np.sum((hit==0)&(accept==1))),
                           valid={k:v["valid"] for k,v in diag["arms"].items()})
        provenance[model]=dict(source=str((BASE/folder.name).relative_to(hosted.ROOT)),
                               source_proof_sha256=analysis.digest(proof_file),raw_sha256=proof["models"][model]["snapshot_sha256"])
    out=dict(offers=2934,sellers=978,received_per_model=9204,actual=full["actual_counts"],models=models,proofs=provenance)
    OUT.mkdir(exist_ok=True,parents=True);analysis.write_json(OUT/"results.json",out)
    text=["# Disjoint replication on 2,934 real offers","",
          "Each model predicted the same manual decisions from 978 additional sellers. Five earlier decisions were available from the actual seller or one matched seller. The primary three conditions account for 8,802 responses per model. Two twenty-example conditions add 402 responses.","",
          "| Model | Real | Similar | None | Real minus similar, 95% interval | Real minus always accepting, 95% interval |",
          "|---|---:|---:|---:|---:|---:|"]
    for r in models.values():
        fmt=lambda g:f"{g['difference_pp']:+.2f} pp ({g['bootstrap_95_pp'][0]:+.2f} to {g['bootstrap_95_pp'][1]:+.2f})"
        a=r["actions"];text.append(f"| {r['name']} | {a['own5']}/2934 | {a['matched5']}/2934 | {a['none']}/2934 | {fmt(r['gain'])} | {fmt(r['own_minus_always_accept'])} |")
    text+=["",f"The human sellers accepted {out['actual']['accept']:,}, countered {out['actual']['counter']:,} and declined {out['actual']['decline']:,}. The constant-accept comparison was requested after scoring. Intervals resample whole sellers. The added twenty-example conditions use 201 offers. [Complete results and native-receipt hashes](results.json).",""]
    (OUT/"README.md").write_text("\n".join(text))
    return out

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--source",type=Path,default=BASE);build(cli.parse_args().source)
