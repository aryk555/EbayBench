"""Registered 5 vs 10 replication for Claude Opus 5.5 on the original 201-offer history panel."""
import argparse
from decimal import Decimal
import json
import numpy as np

import analysis
import claude_eval as claude
import history_curve as curve
import hosted
from infer import packed, sha
from predict import validate

BASE = claude.BASE/"history-length"

def design():
    paired=[[(c,a) for c,a in batch if a["n"] in (5,10)] for batch in curve.design()]
    assignments=[a for batch in paired for _,a in batch]
    cases={a["case"] for a in assignments}
    assert len(cases)==201 and len(assignments)==804 and len({a["seller"] for a in assignments})==67
    plan=dict(model=claude.MODEL,cases=201,sellers=67,calls=804,arm_lengths=[5,10],
        arms=["own","matched"],roster_sha256=sha(packed(assignments)),prompt_protocol="Identical frozen Modal history-length inputs; original native Claude low-effort, 2048-token structured answer.",
        estimands=["own10-own5","matched10-matched5","(own10-matched10)-(own5-matched5)"],
        budget="USD 10 combined maximum for all original and supplemental Claude generation, including development.",
        bootstrap_draws=20000,bootstrap_seed=24306)
    return paired,plan


def execute(task):
    paired,plan=design();file=BASE/"plan.json";BASE.mkdir(parents=True,exist_ok=True)
    if task=="freeze":
        if file.exists() and claude.load(file)!=plan: raise ValueError("Existing plan differs.")
        hosted.save(file,plan);return
    if claude.load(file)!=plan: raise ValueError("Frozen history-length design changed.")
    groups=[(f"paired-{i:02d}",[c for c,_ in b]) for i,b in enumerate(paired)]
    if task=="run":
        ledger=claude.load(claude.BASE/"usage.json")
        if sum(a.get("returned",0) for a in ledger["attempts"])!=1035:raise ValueError("Original Claude trial has unsettled receipts.")
        cost=ledger["development_micro_usd"]+sum(a["charge_micro_usd"] for a in ledger["attempts"])
        if not claude.run("history",Decimal("10"),groups=groups,output_base=BASE,previous_cost=cost):
            raise SystemExit("Combined spending ceiling reached.")
        return
    forecasts={};sources={}
    for (name,cards),batch in zip(groups,paired):
        assignments={card["request"]:a for card,a in batch}
        for i in range(0,len(cards),10):
            folder=BASE/"test"/name/f"part-{i//10}"
            receipts=claude.replay(folder,cards[i:i+10]);assert len(receipts)==len(cards[i:i+10])
            sources[str(folder.relative_to(hosted.ROOT))]=analysis.digest(folder/"predictions.jsonl")
            for rid,r in receipts.items():
                a=assignments[rid];k=(a["case"],a["source"],a["n"])
                if k in forecasts:raise ValueError("Duplicated native reply.")
                forecasts[k]=validate(r["raw"])["action"] if r["kind"]=="valid" else "invalid"
    if len(forecasts)!=804:raise ValueError("Incomplete comparison.")
    frozen=claude.load(curve.FRAME/"manifest.json")["frozen_sha256"]["answer_key.jsonl"]
    if analysis.digest(curve.FRAME/"answer_key.jsonl")!=frozen:raise ValueError("Answer key changed.")
    keys=analysis.index(curve.FRAME/"answer_key.jsonl","case")
    cs=sorted({k[0] for k in forecasts}); rows=[keys[c] for c in cs]
    bs=analysis.SellerBootstrap(rows,np.ones(len(cs)),20000,24306);mask=np.ones(len(cs),dtype=bool)
    hits={(s,n):np.array([int(forecasts[c,s,n]==keys[c]["action"]) for c in cs]) for s in ("own","matched") for n in (5,10)}
    test={"own10_minus_own5":hits["own",10]-hits["own",5],"matched10_minus_matched5":hits["matched",10]-hits["matched",5]}
    test["change_in_seller_specific_gain"]=test["own10_minus_own5"]-test["matched10_minus_matched5"]
    for n in (5,10):test[f"own_minus_matched_at_{n}"]=hits["own",n]-hits["matched",n]
    out=dict(model=claude.MODEL,offers=len(cs),sellers=67,received=len(forecasts),valid=sum(v!="invalid" for v in forecasts.values()),
             correct={f"{s}{n}":int(x.sum()) for (s,n),x in hits.items()},
             comparisons={k:bs.estimate(v,mask) for k,v in test.items()},sources=sources,case_ids=cs)
    hosted.save(BASE/"results.json",out)
    (BASE/"README.md").write_text("# Claude on five versus ten examples\n\n201 offers from 67 sellers, the same cases and exact prompts as the three Modal models.\n\n"+
        "\n".join(f"- {k}: {v}/201 correct." for k,v in out["correct"].items())+"\n\n"+
        "\n".join(f"- {k}: {v['difference_pp']:+.1f} points; 95% seller interval {v['bootstrap_95_pp'][0]:+.1f} to {v['bootstrap_95_pp'][1]:+.1f}." for k,v in out["comparisons"].items())+
        "\n\n[All raw receipt hashes, case IDs and scores](results.json)\n")
    claude.publish(BASE)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("task",choices=("freeze","run","score"));execute(cli.parse_args().task)
