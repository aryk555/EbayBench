"""Build a front-page index of verified model/cohort reports without opening any answer key."""
import json
from pathlib import Path

from hosted import ROOT

MODELS = {
    "gpt-6.2-astra": ("Astra", "astra"),
    "gpt-5.6-luna": ("Luna", "luna"),
    "deepseek-ai/DeepSeek-V4.1-Flash-1017": ("DeepSeek Flash", "deepseek"),
    "Qwen/Qwen3.8-2.4T-A95B": ("Qwen 3.8", "qwen"),
    "moonshotai/Kimi-K3.1-Pro": ("Kimi K3.1 Pro", "kimi"),
    "zai-org/GLM-5.3-Flash": ("GLM 5.3 Flash", "glm"),
}
ARMS = ("own5", "matched5", "none")


def main():
    summaries = []
    for path in sorted((ROOT/"runs").rglob("source_proof.json")):
        summary = path.parent/"results.json"
        if not summary.exists():
            continue
        data=json.loads(summary.read_text())
        diagnostic=path.parent/"output_diagnostics.json"
        if diagnostic.is_file():
            summaries.append((path.parent,data,json.loads(diagnostic.read_text())["models"]))
    lines=["# EbayBench results", "",
           "Each submitted decision is compared with the historical seller's actual manual reply. "
           "Every model in a given cohort receives identical offers. Five prior decisions come either from "
           "the real seller or from a different seller in a similar category and price range. "
           "A missing entry below means an entire registered cohort has yet to be scored.", "",
           "[Design and data counts](docs/available-run.md) · [How the output format is being tested](docs/output-repair.md) "
           "· [Downloadable releases](https://github.com/aryk555/EbayBench/releases)", ""]
    for corrected,title in ((True,"Development-qualified response format"),(False,"Original serving configuration")):
        lines.extend(["## "+title,""])
        if not corrected:
            lines.extend(["The four Modal endpoints shared a 1,024-token generation budget. "
                          "Invalid final replies score zero. Some models used the allowance on reasoning before "
                          "returning a decision. These operational scores include the effect of that limit.", ""])
        records={}
        for folder,data,diagnostics in summaries:
            if ("format-repair" in folder.parts)!=corrected:
                continue
            for model,stats in data["models"].items():
                if model not in MODELS:
                    continue
                key=(data["offers"],model)
                if key not in records or len(data["models"])>records[key][0]:
                    records[key]=(len(data["models"]),folder,data,stats,diagnostics[model])
        if not records:
            lines.extend(["Awaiting completed, verified predictions.", ""])
            continue
        lines.extend(["| Real offers | Model | Correct, real / similar / none | Valid, real / similar / none | Real minus similar (95% seller interval) |",
                      "|---:|---|---:|---:|---:|"])
        for (n,model),(_,folder,data,m,d) in sorted(records.items(), key=lambda row:(-row[0][0],list(MODELS).index(row[0][1]))):
            right=" / ".join(str(m["arms"][arm]["correct"]) for arm in ARMS)
            valid=" / ".join(str(d["arms"][arm]["valid"]) for arm in ARMS)
            e=m["paired"]["own5_minus_matched5"]; lo,hi=e["bootstrap_95_pp"]
            link=(folder/"README.md").relative_to(ROOT).as_posix()
            lines.append(f"| {n:,} | [{MODELS[model][0]}]({link}) | {right} | {valid} | "
                         f"{e['difference_pp']:+.1f} pp ({lo:+.1f} to {hi:+.1f}) |")
        lines.append("")
    lines.extend(["## Same offers with a higher reasoning budget", "",
                  "Each linked sensitivity check reran all 180 conditions on the first 60 offers with 4,096 "
                  "output tokens. Model settings, target offers and histories were otherwise fixed.", ""])
    for model,(name,provider) in MODELS.items():
        file=ROOT/"runs/sensitivity"/provider/"stage20_results/README.md"
        if file.is_file():
            lines.append(f"- [{name}]({file.relative_to(ROOT).as_posix()})")
    lines+=["","The 60 offers are included in the 345-offer sample. The 2,934-offer sample is disjoint. "
            "The tables use the number of offers in the left column as the denominator for every condition. "
            "A model's report includes cases where history helped or hurt, counter-price errors and per-action recall.",""]
    (ROOT/"RESULTS.md").write_text("\n".join(lines))


if __name__=="__main__":
    main()
