"""Build a dated hackathon summary from published scores and collection receipts."""
from datetime import datetime
from zoneinfo import ZoneInfo
import json
from pathlib import Path

from hosted import ROOT, RUNS
from original_report import NAMES, take

def read(f):
    return json.loads(f.read_text())


def make():
    base=RUNS/"format-repair"
    day=datetime.now(ZoneInfo("America/New_York")).strftime("%B %d, %I:%M %p Eastern")
    lines=[f"# EbayBench progress · {day}", "",
           "Can an AI learn how one particular seller responds to offers? The answer key is the actual manual reply to the first offer on a held-out listing. Each target is shown three times in isolated contexts. The two history prompts contain five earlier decisions formatted identically. A matched seller is a different seller with similar items, asking prices and discounts.", ""]
    for stage in ("deadline","stage20"):
        d=take(stage)
        if d is None: continue
        n=d["offers"]; models=d["models"];sz=len(models)
        path=(RUNS/"original-five"/stage if sz==7 else RUNS/"original-five/checkpoints"/f"{stage}-{sz}-models").relative_to(ROOT)
        lines.extend([f"## {n} identical offers from {d['sellers']} sellers","",
                      "| Model | Real history | Similar history | No history | Real minus similar, 95% seller interval | Real minus none | Fixed / spoiled | Valid replies |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|"])
        for model,m in models.items():
            a=m["arms"]; g=m["paired"]["own5_minus_matched5"];lo,hi=g["bootstrap_95_pp"]
            row=[NAMES[model]]+[f"{a[arm]['correct']}/{n}" for arm in ("own5","matched5","none")]
            row+=[f"{g['difference_pp']:+.1f} pp ({lo:+.1f}, {hi:+.1f})",
                  f"{m['paired']['own5_minus_none']['difference_pp']:+.1f} pp",
                  f"{g['fixed']} / {g['spoiled']}",f"{sum(v['valid'] for v in d['valid'][model]['arms'].values())}/{n*3}"]
            lines.append("| "+" | ".join(row)+" |")
        mix=d["actual_counts"]
        lines.extend(["",f"Human decisions: {mix.get('accept',0)} accepts, {mix.get('decline',0)} declines, {mix.get('counter',0)} counters. Counts show correct actions. Interval estimates resample whole sellers.", "",
                      f"[Two-page report]({path}/report.pdf) · [Graph]({path}/accuracy.png) · [All action-specific and price results]({path}/results.json)",""])
    if (RUNS/"claude/results/deadline/audit.json").is_file():
        lines+=["## Descriptive comparison requested after scoring","",
                "The human sellers accepted 264 of 345 offers (76.5%). Always accepting would get those 264 right. Claude with genuine history got 267 right: it correctly identified 48 declines or counters while missing 45 accepts. Its net edge is three offers, +0.9 points (95% whole-seller interval −5.2 to +7.2). Qwen got 259, Kimi 252, and DeepSeek 245. The evidence is stronger for learning this seller relative to another seller than for improving total accuracy over always accepting.",""]
    timed=RUNS/"deadline/timed750/results/results.json"
    if timed.is_file():
        t=read(timed);models=t["models"]
        lines.extend([f"## Timed five-model checkpoint: {t['offers']} offers, {t['sellers']} sellers","",
                      "This secondary roster was frozen during collection using the original dispatch order. Each included offer has all three responses for each of the five models.",""])
        for model,m in models.items():
            a=m["arms"];g=m["paired"]["own5_minus_matched5"]
            lines.append(f"- {NAMES[model]}: {a['own5']['correct']} real / {a['matched5']['correct']} similar / {a['none']['correct']} no history; real minus similar {g['difference_pp']:+.1f} points.")
        lines+=["","[Full timed report, intervals and two examples](runs/deadline/timed750/results/README.md)",""]
    lines+=["## Collection status","","The 345-offer table above lists models with scored results across all three conditions. Each complete model contributes 1,035 predictions. The following receipts track the Codex and Claude runs.",""]
    for model,v in read(RUNS/"deadline/collection_status.json")["predictions"]["bounded115"]["received"].items():
        lines.append(f"- {NAMES[model]}: {v:,}/1,035 recorded.")
    ledger=RUNS/"claude/usage.json"
    if ledger.exists():
        u=read(ledger)
        total=sum(e.get("returned",0) for e in u["attempts"])
        cost=(u["development_micro_usd"]+sum(e.get("charge_micro_usd",0) for e in u["attempts"]))/1e6
        lines.append(f"- Claude Opus 5.5: {total:,}/1,035 recorded. Settled Claude API use including development: USD {cost:.2f}.")
    lines+=["- GLM uses its separately qualified 32,768-token serving configuration. [Raw development qualification](runs/format-repair/standalone-glm/qualification.json).","","## Disjoint replication","","The larger frozen sample adds 2,934 offers from 978 different sellers. Per model, 8,802 calls cover the three primary conditions and 402 additional calls cover a twenty-example subset.",""]
    for model in ("deepseek","qwen","kimi"):
        rep=base/f"results/direct/{model}_expanded_results"
        if (rep/"results.json").is_file():
            data=read(rep/"results.json")
            m=next(iter(data["models"].values()));g=m["paired"]["own5_minus_matched5"]
            lines.append(f"- {model}: all 9,204 predictions complete. Real-history accuracy {m['arms']['own5']['accuracy_pct']:.1f}%, gain {g['difference_pp']:+.1f} points. [Report]({rep.relative_to(ROOT)}/README.md).")
        else:
            f=base/f"test/direct/{model}/expanded/progress.json"
            if f.is_file():lines.append(f"- {model}: {read(f)['receipts']:,}/9,204 recorded.")
    lines+=["","## Additional history-length experiment","","The table counts correct predictions using the real seller’s history on the same 201 offers from 67 sellers. Each offer kept the same comparison seller at every tested length. DeepSeek, Qwen and Kimi returned 4,824 valid predictions across four lengths and both history conditions.","",
            "| Model | 5 examples | 10 examples | 15 examples | 20 examples |","|---|---:|---:|---:|---:|"]
    for model in ("deepseek","qwen","kimi"):
        v=read(base/f"history-length/results/direct/{model}/67-sellers/results.json")
        lines.append("| "+NAMES[v['model']]+" | "+" | ".join(f"{v['lengths'][str(i)]['own']['correct']}/{v['offers']}" for i in (5,10,15,20))+" |")
    claude = RUNS / "claude/history-length/results.json"
    if claude.is_file():
        v = read(claude)
        lines.append(f"| [Claude Opus 5.5]({claude.parent.relative_to(ROOT)}/README.md) | "
                     f"{v['correct']['own5']}/{v['offers']} | {v['correct']['own10']}/{v['offers']} | — | — |")
        change = v['comparisons']['change_in_seller_specific_gain']
        lo, hi = change['bootstrap_95_pp']
        lines.extend(["", f"Claude tested five and ten examples. Its advantage over similar-seller history changed by "
                      f"{change['difference_pp']:+.1f} percentage points (95% seller interval {lo:+.1f} to {hi:+.1f})."])
    lines+=["","Ten scored highest for DeepSeek, Qwen and Kimi on this group. The primary benchmark keeps five examples."]
    glm = base / "standalone-glm"
    for result in sorted((glm / "history-length/results").glob("*/glm/*/results.json")):
        v = read(result)
        scores = ", ".join(f"{v['lengths'][str(i)]['own']['correct']}/{v['offers']}" for i in (5,10,15,20))
        lines.extend(["", f"On a separate history-length comparison of {v['offers']} offers from {v['sellers']} sellers, "
                      f"GLM scored {scores} at 5, 10, 15 and 20 examples, respectively. "
                      f"[GLM report]({result.parent.relative_to(ROOT)}/README.md)."])
    lines+=["",
        "[Length report](runs/format-repair/history-length/summary/67-sellers/report.pdf) · [Sampling and data restrictions](docs/available-run.md) · [Research assessment and track fit](docs/research-brief.md) · [All scored cohorts](RESULTS.md) · [Reproducible releases](https://github.com/aryk555/EbayBench/releases)",""]
    (ROOT/"RUN_STATUS.md").write_text("\n".join(lines))

if __name__=="__main__":
    make()
