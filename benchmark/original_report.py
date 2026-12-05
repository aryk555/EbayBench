"""Assemble the seven original-five results only after they cover identical real offers."""
import csv
import json
from pathlib import Path

import numpy as np
from pypdf import PdfReader
import pypdfium2 as pdfium
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas

from analysis import SellerBootstrap, digest, write_json
from deadline_brief import X, WIDTH, MUTED, example, h2, header, label, para
from hosted_brief import NAMES, graph, small_table
import hosted

CLAUDE = "claude-opus-5-5"
GLM = "zai-org/GLM-5.3-Flash"
ASTRA = "gpt-6.2-astra"
ARMS = ("own5","matched5","none")
NAMES[CLAUDE] = "Claude Opus 5.5"


def load(path):
    return json.loads(path.read_text())


def read(folder, claude=False):
    proof_file = folder/("audit.json" if claude else "source_proof.json")
    proof = load(proof_file)
    expected = proof["outputs" if claude else "outputs_sha256"]
    for file in ("results.json","case_scores.csv","output_diagnostics.json"):
        if expected[file] != digest(folder/file):
            raise ValueError("One of the completed source reports changed.")
    with (folder/"case_scores.csv").open() as f:
        rows = {}
        for r in csv.DictReader(f):
            model = rows.setdefault(r["model"],{})
            key=(r["case"],r["condition"])
            if key in model: raise ValueError("Repeated case in a source report.")
            model[key]=r
    return load(folder/"results.json"), load(folder/"output_diagnostics.json"), rows, digest(proof_file)


def take(stage):
    repaired=hosted.RUNS/"format-repair"
    standalone=repaired/"standalone-glm"
    available = repaired/"results/direct"
    panel = available/f"five_direct_{stage}_results"
    if not (panel/"source_proof.json").is_file():
        panel = available/f"modal_only_{stage}_results"
    if not (panel/"source_proof.json").is_file():
        return
    paths=[(panel,False)]
    if (standalone/"qualification.json").is_file():
        glm_profile=load(standalone/"qualification.json")["profile"]
        glm=standalone/"results"/glm_profile/f"glm_{stage}_results"
        if (glm/"source_proof.json").is_file():
            paths.append((glm,False))
    claude=hosted.RUNS/"claude/results"/stage
    if (claude/"audit.json").is_file():
        paths.append((claude,True))
    groups=[read(p,cl) for p,cl in paths]
    summary,diag,scores={}, {}, {}
    for result,valid,rows,_ in groups:
        if (result["actual_counts"],result["offers"],result["sellers"]) != tuple(groups[0][0][k] for k in ("actual_counts","offers","sellers")):
            raise ValueError("Source cohort changed.")
        if set(summary)&set(result["models"]): raise ValueError("A model appears twice in the seven-model panel.")
        summary.update(result["models"]);diag.update(valid["models"]);scores.update(rows)
    anchor=ASTRA if ASTRA in scores else next(iter(summary))
    reference=scores[anchor]
    for model,items in scores.items():
        if items.keys()!=reference.keys(): raise ValueError("Different cases or conditions: " + model)
        if any(items[k][f]!=reference[k][f] for k in reference for f in ("request","seller","actual","actual_counter","ask","offer")):
            raise ValueError("A model received a different case or outcome.")
    cases=sorted(c for c,arm in reference if arm=="own5")
    keys=[reference[c,"own5"] for c in cases];n=len(keys)
    sampler=SellerBootstrap(keys,np.ones(n),20000,24306); include=np.ones(n,dtype=bool)
    def hit(model,arm): return np.array([int(scores[model][c,arm]["correct"]) for c in cases])
    ref=hit(anchor,"own5");refgain=ref-hit(anchor,"matched5")
    between={}
    for model in summary:
        if model==anchor: continue
        own=hit(model,"own5")
        between[model]={"own_accuracy_minus_reference":sampler.estimate(own-ref,include,6),
                        "seller_gain_minus_reference":sampler.estimate(own-hit(model,"matched5")-refgain,include,6)}
    # Descriptive benchmark requested after seeing the action mix; no tuning on targets.
    all_accept=np.array([int(row["actual"]=="accept") for row in keys])
    accept_reference={}
    for model in summary:
        own=hit(model,"own5")
        accept_reference[model]=dict(
            constant_correct=int(all_accept.sum()),own_correct=int(own.sum()),
            non_accepts_correct=int(np.sum((own==1)&(all_accept==0))),
            accepts_missed=int(np.sum((own==0)&(all_accept==1))),
            own_minus_constant=sampler.estimate(own-all_accept,include))
    sources={str(p.relative_to(hosted.ROOT)):g[3] for (p,_),g in zip(paths,groups)}
    return dict(models=summary,valid=diag,offers=n,sellers=len({k['seller'] for k in keys}),
                actual_counts=groups[0][0]["actual_counts"],examples=groups[0][0]["illustrations_selected_after_scoring"][:2],
                reference_model=anchor, paired_model_comparisons=between,
                post_hoc_accept_reference=accept_reference, sources=sources)


def render(folder, d):
    n,sellers=d["offers"],d["sellers"]
    c=Canvas(str(folder/"report.pdf"),pagesize=letter,invariant=True,pageCompression=1)
    c.setTitle("EbayBench | The original five-example comparison")
    header(c,1,sellers,n);label(c,X,703,"Can AI predict this particular seller?",24,"Times-Bold")
    ref=d["reference_model"]; main=d["models"][ref];a=main["arms"]["own5"];dg=main["paired"]["own5_minus_matched5"]
    y=para(c,680,f"With five earlier decisions from the actual seller, {NAMES[ref]} correctly predicted <b>{a['correct']}/{n} "
           f"({a['accuracy_pct']:.1f}%)</b>. It gained <b>{dg['difference_pp']:+.1f} percentage points</b> against an "
           f"equally long history from a similar seller. All {len(d['models'])} models saw the same held-out offers from {sellers} real sellers.",11.1,15)
    y=h2(c,y-8,"Correct actions out of "+str(n))
    tbl=[]
    for name,m in d["models"].items():
        arms=m["arms"];g=m["paired"]["own5_minus_matched5"];lo,hi=g["bootstrap_95_pp"]
        tbl.append((NAMES[name],*[str(arms[z]["correct"]) for z in ARMS],f'{g["difference_pp"]:+.1f} ({lo:+.1f}, {hi:+.1f})',
                    f'{g["fixed"]} / {g["spoiled"]}'))
    y=small_table(c,y,["Model","Real","Similar","None","Real minus similar (95% CI)","Fixed / spoiled"],tbl,[103,44,45,47,169,90])
    y=graph(c,{"models":d["models"]},X,y-6,WIDTH)
    y=para(c,y-7,"The graph shows action accuracy on a 0–100% scale. A fix is an offer on which real history "
           "changed a wrong prediction to a correct one. A spoil is the reverse. Each 95% interval resamples whole "
           "sellers so that their three predictions stay together.",9.6,13)
    valid=sum(m["arms"][arm]["valid"] for m in d["valid"].values() for arm in ARMS)
    mix=d['actual_counts']
    y=para(c,y-8,f"The sellers accepted {mix.get('accept',0)}, declined {mix.get('decline',0)} and countered "
           f"{mix.get('counter',0)} times. The models returned {valid:,} valid decisions out of {n*3*len(d['models']):,}. Invalid responses "
           "count as wrong. Vendor interfaces and reasoning settings differ, which limits any ranking of general intelligence.",9.5,12.5)
    if y<48: raise ValueError("Page one overflow.")
    c.showPage();header(c,2,sellers,n)
    label(c,X,701,"What the experiment measures",23,"Times-Bold")
    y=para(c,679,"The model sees a buyer's first offer, asking price and category. A <b>matched seller</b> is a different "
           "seller who handled similar items, prices and discounts. Their five earlier decisions look identical in format "
           "to the actual seller's five. A fresh context receives each prompt. The answer key is the real seller's manual response.",10.6,14)
    y=h2(c,y-5,"Counteroffers with the real seller's history")
    tbl=[]
    for name,m in d["models"].items():
        a=m["arms"]["own5"];counter=a["by_actual_action"]["counter"]; err=a["counter_prices"]["conditional"]["median_abs_pct_ask"]
        tbl.append((NAMES[name],f"{counter['correct']}/{counter['total']}",f"{err:.1f}%" if err is not None else "—"))
    y=small_table(c,y,["Model","True counters predicted","Median absolute price error / ask"],tbl,[120,155,220])
    y=para(c,y,"Only offers where the model and human both countered enter the price error. Its denominator is the "
           "numerator in the middle column. Linked results include errors on common cases across all three conditions.",9,12,color=MUTED)
    y=h2(c,y-3,"Two real offers, selected after scoring")
    for e in d["examples"]: y=example(c,y,e)
    y=h2(c,y-3,"Why a researcher or product team would use it")
    y=para(c,y,"This tests whether an assistant can infer an individual's behavior from past decisions. A revenue trial "
           "could randomize draft replies and measure proceeds and seller overrides. A consumer safety trial could measure "
           "false acceptances and when the agent seeks approval. Historical agreement cannot establish consent or the revenue "
           "of an offer that was never made. Next, replicate on fresh private sellers and preregister the model comparisons.",9.4,12.5)
    if y<48: raise ValueError("Page two overflow.")
    c.showPage();c.save()
    if len(PdfReader(folder/"report.pdf").pages)!=2: raise ValueError("Expected a two-page report.")
    chart=Canvas(str(folder/"accuracy.pdf"),pagesize=(612,285),invariant=True)
    label(chart,X,258,"Action accuracy on the same "+str(n)+" offers",17,"Times-Bold")
    graph(chart,{"models":d["models"]},X,228,WIDTH);chart.showPage();chart.save()
    with pdfium.PdfDocument(folder/"accuracy.pdf") as pdf: pdf[0].render(scale=2).to_pil().save(folder/"accuracy.png")


def main():
    completed = {}
    for stage in ("stage20","deadline"):
        data=take(stage)
        completed[stage]=data
        if data is None: continue
        count=len(data["models"])
        folder=hosted.RUNS/"original-five"
        dest=folder/stage if count==7 else folder/"checkpoints"/f"{stage}-{count}-models"
        dest.mkdir(parents=True,exist_ok=True)
        render(dest,data);write_json(dest/"results.json",data)
        import os
        sources="\n".join(f"- [{p}]({os.path.relpath(hosted.ROOT/p,dest)})" for p in data["sources"])
        (dest/"README.md").write_text(f"# {count} models on the original five-example trial\n\n"
            f"{data['offers']} identical real offers from {data['sellers']} sellers. "
            "Only models with completed, independently replayed cohorts enter this report.\n\n"
            "[Two-page report](report.pdf) · [Accuracy graph](accuracy.png) · "
            "[Full numerics and pairwise comparisons](results.json)\n\n"
            "## Verifiable sources\n\n"+sources+"\n")

    if (Path(__file__).parent/"replication_summary.py").is_file():
        from replication_summary import build as summarize_replication
        summarize_replication()
    if (Path(__file__).parent/"hackathon_brief.py").is_file():
        from hackathon_brief import build
        build(completed.get("deadline"),completed.get("stage20"))


if __name__=="__main__":
    main()
