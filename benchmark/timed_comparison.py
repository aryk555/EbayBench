"""Compare six model families on exactly the frozen 139 cases and original request IDs."""
from collections import defaultdict
import csv
import json
import numpy as np

import analysis
import hosted

ROOT=hosted.RUNS/"deadline/timed750"

def load_csv(f):
    result=defaultdict(dict)
    with f.open() as inp:
        for row in csv.DictReader(inp):
            k=(row["case"],row["condition"])
            if k in result[row["model"]]: raise ValueError("Duplicate model/case/arm.")
            result[row["model"]][k]=row
    return result

def main():
    if not (ROOT/"results/case_scores.csv").exists():return
    claude=hosted.RUNS/"claude/results/deadline"
    if not (claude/"audit.json").is_file():return
    proof=json.loads((claude/"audit.json").read_text())
    if proof["outputs"]["case_scores.csv"]!=analysis.digest(claude/"case_scores.csv"):
        raise ValueError("Claude scores changed.")
    scores=load_csv(ROOT/"results/case_scores.csv");model="claude-opus-5-5"
    base=scores["gpt-6.2-astra"];cl=load_csv(claude/"case_scores.csv")[model]
    scores[model]={k:cl[k] for k in base}
    cases=sorted(c for c,arm in base if arm=="own5")
    if cases!=json.loads((ROOT/"plan.json").read_text())["case_ids"]:raise ValueError("Roster mismatch.")
    for group in scores.values():
        if group.keys()!=base.keys():raise ValueError("Missing conditions.")
        for key,row in group.items():
            if any(row[f]!=base[key][f] for f in ("request","seller","actual","ask","offer","actual_counter")):
                raise ValueError("Different prompt or actual outcome.")
    rows=[base[c,"own5"] for c in cases];sampler=analysis.SellerBootstrap(rows,np.ones(len(rows)),20000,24306)
    mask=np.ones(len(rows),dtype=bool);data={};hit={}
    for m,group in scores.items():
        h={a:np.array([int(group[c,a]["correct"]) for c in cases]) for a in ("own5","matched5","none")}
        hit[m]=h["own5"]
        data[m]=dict(correct={a:int(x.sum()) for a,x in h.items()},seller_gain=sampler.estimate(h["own5"]-h["matched5"],mask))
    comparisons={m:{other:sampler.estimate(hit[m]-hit[other],mask,5) for other in hit if m!=other}
                 for m in ("gpt-6.2-astra","gpt-5.6-luna")}
    d=dict(offers=len(cases),sellers=len({r["seller"] for r in rows}),models=data,own_accuracy_differences=comparisons,
           note="Descriptive six-model comparison on the 139-case timed roster; confidence intervals resample whole sellers.",
           source_sha256={"timed_case_scores":analysis.digest(ROOT/"results/case_scores.csv"),"claude_case_scores":analysis.digest(claude/"case_scores.csv")})
    analysis.write_json(ROOT/"six-model-comparison.json",d)
    for m,r in data.items():print(m,r["correct"],round(r["seller_gain"]["difference_pp"],1))
    for m,g in comparisons.items():print(m,"minus Claude",g[model])
if __name__=="__main__":main()
