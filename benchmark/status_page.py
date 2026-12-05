"""Build a front-page index of verified model/cohort reports without opening any answer key."""
import json
from pathlib import Path

from analysis import digest
from format_comparison import read_summary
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


def panel_rows(folders, profile, repair_root=Path('runs/format-repair')):
    records = {}
    for folder in sorted(folders):
        diag_file = folder / "output_diagnostics.json"
        if not (folder / "source_proof.json").is_file() or not diag_file.is_file():
            continue
        data, proof = read_summary(folder, profile, repair_root)
        if digest(diag_file) != proof["outputs_sha256"][diag_file.name]:
            raise ValueError(f"Diagnostic checksum changed in {folder}.")
        diagnostics = json.loads(diag_file.read_text())["models"]
        for model, stats in data["models"].items():
            key = (data["offers"], model)
            size = len(data["models"])
            if key not in records or size > records[key][0]:
                records[key] = (size, folder, stats, diagnostics[model])
    if not records:
        return ["Awaiting completed, verified predictions.", ""]
    rows = ["| Real offers | Model | Correct, real / similar / none | Valid, real / similar / none | Real minus similar (95% seller interval) |",
            "|---:|---|---:|---:|---:|"]
    for (n, model), (_, folder, m, d) in sorted(records.items(), key=lambda row: (-row[0][0], list(MODELS).index(row[0][1]))):
        right = " / ".join(str(m["arms"][arm]["correct"]) for arm in ARMS)
        valid = " / ".join(str(d["arms"][arm]["valid"]) for arm in ARMS)
        e = m["paired"]["own5_minus_matched5"]
        lo, hi = e["bootstrap_95_pp"]
        link = (folder / "README.md").relative_to(ROOT).as_posix()
        rows.append(f"| {n:,} | [{MODELS[model][0]}]({link}) | {right} | {valid} | "
                    f"{e['difference_pp']:+.1f} pp ({lo:+.1f} to {hi:+.1f}) |")
    return [*rows, ""]


def main():
    runs = ROOT / "runs"
    repaired = runs / "format-repair"
    lines = ["# EbayBench results", "",
             "Each submitted decision is compared with the historical seller's actual manual reply. "
             "Every model in a given cohort receives identical offers. Five prior decisions come either from "
             "the real seller or from a different seller in a similar category and price range. "
             "A missing entry means a registered cohort has yet to be scored.", "",
             "[Design and data counts](docs/available-run.md) · [Response format study](docs/output-repair.md) "
             "· [Downloadable releases](https://github.com/aryk555/EbayBench/releases)", ""]
    for stage in ("deadline","stage20"):
        reports = runs / "original-five"
        results = reports / stage / "results.json"
        if not results.is_file():
            checkpoints = (reports / "checkpoints").glob(f"{stage}-*-models/results.json")
            results = max(checkpoints, key=lambda p: int(p.parent.name.split("-")[-2]), default=None)
        if results:
            cohort = json.loads(results.read_text())
            folder = results.parent.relative_to(ROOT)
            lines.extend([f"**[{len(cohort['models'])} models on the same {cohort['offers']} offers]({folder}/README.md)** "
                          f"· [Two-page report]({folder}/report.pdf) · [Graph]({folder}/accuracy.png)", ""])
    panels = [
        ("direct", "Direct answers with an 8,192-token allowance",
         "DeepSeek, Qwen and Kimi qualified for direct answers on separate development offers. "
         "The Astra and Luna rows reuse the original isolated Codex predictions for those offers."),
        ("reasoning", "Fallback with default reasoning and a 16,384-token allowance",
         "This panel requires all four Modal models to qualify on the same fallback setting. "
         "Any Codex rows reuse the original isolated calls."),
        (None, "Original serving configuration",
         "The Modal endpoints shared a 1,024-token generation budget. Invalid final replies score zero. "
         "Some models used the allowance on reasoning before returning a decision."),
    ]
    for profile, title, note in panels:
        lines.extend(["## "+title, "", note, ""])
        if profile:
            folders = (repaired / "results" / profile).glob("*_results")
            links = []
            for dest in ("final", "final-fallback"):
                source = repaired / dest / "source.json"
                if source.is_file() and json.loads(source.read_text())["profile"] == profile:
                    label = "Five-model brief" if dest == "final" else "Six-model brief"
                    links.append(f"[{label}]({source.parent.relative_to(ROOT)}/report.pdf)")
            comparison = repaired / "comparison" / profile / "README.md"
            if comparison.is_file():
                links.append(f"[Change from the original format]({comparison.relative_to(ROOT)})")
            if links:
                lines.extend([" · ".join(links), ""])
        else:
            folders = [f for family in ("deadline", "expanded") for f in (runs / family).glob("*_results")]
        lines.extend(panel_rows(folders, profile))

    standalone = repaired / 'standalone-glm'
    if (standalone / 'plan.json').is_file():
        plan = (standalone / 'plan.json').relative_to(ROOT)
        lines.extend(["## Separately qualified GLM deployment", "",
                      f"GLM has an independent development gate and uses its own serving configuration. [Registered addendum]({plan})", ""])
        if (standalone / 'qualification.json').is_file():
            q = json.loads((standalone / 'qualification.json').read_text())
            profile = q['profile']
            lines.extend([f"Selected setting: {profile or 'neither qualified'}. "
                          f"[Development replay]({standalone.relative_to(ROOT)}/qualification.json)", ""])
            if profile:
                lines.extend(panel_rows((standalone / 'results' / profile).glob('*_results'), profile,
                                        standalone.relative_to(ROOT)))
                for file in sorted((standalone/'history-length/results'/profile/'glm').glob('*/README.md')):
                    length = json.loads((file.parent / "results.json").read_text())
                    lines.extend([f"[GLM history length, {length['offers']} offers from {length['sellers']} sellers]({file.relative_to(ROOT)})", ""])
        else:
            lines.extend(["Awaiting development qualification.", ""])

    lengths = repaired / "history-length"
    lines.extend(["## How many examples help?", "",
                  "The same 201 offers from 67 sellers support 5, 10, 15 and 20 prior decisions "
                  "from each of the same two sellers. A first checkpoint uses 30 of those offers. "
                  "The change in the real-minus-similar advantage measures whether learning more "
                  "about this particular person improves the prediction.", ""])
    for sellers in (67,10):
        graph = lengths / "summary" / f"{sellers}-sellers" / "report.pdf"
        if graph.is_file():
            lines.append(f"- [{sellers*3} offers, comparison graph]({graph.relative_to(ROOT)})")
        for provider in ("deepseek","qwen","kimi"):
            page = lengths / "results/direct" / provider / f"{sellers}-sellers/README.md"
            if page.is_file():
                lines.append(f"- [{provider}, {3*sellers} paired offers]({page.relative_to(ROOT)})")
        if sellers == 67:
            claude = runs / "claude/history-length"
            if (claude / "results.json").is_file():
                length = json.loads((claude / "results.json").read_text())
                lines.append(f"- [Claude Opus 5.5, five versus ten examples on {length['offers']} paired offers]({claude.relative_to(ROOT)}/README.md)")
    lines.extend(["", "## Claude on the original 345 offers", ""])
    for stage in ("deadline","stage20"):
        folder = runs / "claude/results" / stage
        if (folder / "audit.json").is_file():
            lines.append(f"- [Claude scored on {'345' if stage=='deadline' else '60'} offers]({(folder/'report.pdf').relative_to(ROOT)})")
        compared = runs / "claude/comparisons" / stage / "README.md"
        if compared.is_file():
            lines.append(f"- [Paired cross-model comparison, {stage}]({compared.relative_to(ROOT)})")
    if not (runs / "claude/results/stage20/audit.json").is_file():
        lines.append("Awaiting a completed first Claude checkpoint.")
    lines.append("")
    lines.extend(["## Same offers with a higher reasoning budget", "",
                  "Each linked sensitivity check reran all 180 conditions on the first 60 offers with 4,096 "
                  "output tokens. Model settings, target offers and histories were otherwise fixed.", ""])
    for name, provider in MODELS.values():
        file = runs / "sensitivity" / provider / "stage20_results/README.md"
        if file.is_file():
            lines.append(f"- [{name}]({file.relative_to(ROOT).as_posix()})")
    lines += ["", "The 60 offers are included in the 345-offer sample. The 2,934-offer sample is disjoint. "
              "The tables use the number of offers in the left column as the denominator for every condition. "
              "A model's report includes cases where history helped or hurt, counter-price errors and per-action recall.", ""]
    (ROOT / "RESULTS.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
