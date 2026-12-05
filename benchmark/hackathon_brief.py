"""Render the fixed-offer benchmark and its separate history-length comparisons."""
import json
from math import ceil, floor

import pypdfium2 as pdfium
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas

import hosted
from analysis import digest
from deadline_brief import BLUE, INK, MUTED, RIGHT, RULE, X, action, h2, label, para, price
from hosted_brief import NAMES, small_table

REPO = "https://github.com/aryk555/EbayBench"
DATASET = "https://www.nber.org/research/data/best-offer-sequential-bargaining"
CLAUDE = "claude-opus-5-5"
GLM = "zai-org/GLM-5.3-Flash"
DISPLAY = {**NAMES, CLAUDE: "Claude Opus 5.5",
           "gpt-6.2-astra": "GPT-6.2 Astra", "gpt-5.6-luna": "GPT-5.6 Luna"}


def read(path):
    return json.loads(path.read_text())


def rate(correct, total):
    return f"{correct}/{total} ({100 * correct / total:.1f}%)"


def comparison(effect):
    lo, hi = effect["bootstrap_95_pp"]
    return f"{effect['difference_pp']:+.1f} ({lo:+.1f} to {hi:+.1f})"


def page_header(c, page, title):
    label(c, X, 750, "EBAYBENCH   /   CORNELL FRONTIER AI EVALUATION HACKATHON",
          8.5, "Helvetica-Bold", BLUE)
    c.setStrokeColor(HexColor(RULE))
    c.line(X, 738, RIGHT, 738)
    label(c, X, 704, title, 26, "Times-Bold")
    c.line(X, 45, RIGHT, 45)
    label(c, X, 28, "EbayBench  /  Data and code", 8.5, color=MUTED)
    c.linkURL(REPO, (X, 23, X + 150, 40), relative=0)
    label(c, RIGHT, 28, f"{page} / 2", 8.5, color=MUTED, align="right")


def finish_page(c, y):
    if y < 52:
        raise ValueError(f"Content overlaps the footer at {y:.1f} points.")
    c.showPage()


def gain_plot(c, top, models):
    """Plot the paired gain and seller-bootstrap interval on one common axis."""
    effects = [(DISPLAY[key], model["paired"]["own5_minus_matched5"])
               for key, model in models.items()]
    lower = min(0, 5 * floor(min(e["bootstrap_95_pp"][0] for _, e in effects) / 5))
    upper = max(5, 5 * ceil(max(e["bootstrap_95_pp"][1] for _, e in effects) / 5))
    left, right = X + 104, RIGHT - 112

    def position(value):
        return left + (right - left) * (value - lower) / (upper - lower)

    bottom = top - 19 * len(effects)
    for tick in range(lower, upper + 1, 5):
        x = position(tick)
        c.setStrokeColor(HexColor(RULE))
        c.setLineWidth(0.6)
        c.line(x, top, x, bottom)
        label(c, x - 3, bottom - 11, str(tick), 8, color=MUTED)
    for i, (name, effect) in enumerate(effects):
        y = top - 9 - 19 * i
        label(c, X, y - 3, name, 9.4, "Helvetica-Bold")
        lo, hi = map(position, effect["bootstrap_95_pp"])
        c.setStrokeColor(HexColor(BLUE))
        c.setFillColor(HexColor(BLUE))
        c.setLineWidth(1.6)
        c.line(lo, y, hi, y)
        c.line(lo, y - 3, lo, y + 3)
        c.line(hi, y - 3, hi, y + 3)
        c.circle(position(effect["difference_pp"]), y, 3.5, fill=1, stroke=0)
        label(c, RIGHT, y - 3, comparison(effect), 8.75, color=INK, align="right")
    return bottom - 19


def primary_page(c, full):
    models, actual = full["models"], full["actual_counts"]
    n, sellers = full["offers"], full["sellers"]
    baseline = actual["accept"]
    gains = [m["paired"]["own5_minus_matched5"]["difference_pp"] for m in models.values()]
    page_header(c, 1, "Can AI predict how this seller negotiates?")
    y = para(c, 680,
             f"On <b>{n} real eBay offers from {sellers} sellers</b>, each of the {len(models)} models "
             "predicted more human decisions correctly with five examples from the actual seller. "
             f"The advantage over five examples from a similar seller ranged from <b>{min(gains):.1f} "
             f"to {max(gains):.1f} percentage points.</b>", 12, 16)
    y = para(c, y - 9,
             "We tested whether a seller assistant can pick up individual preferences. For each opening offer, "
             "the model saw the category, asking price and buyer's offer. In separate prompts we supplied five "
             "earlier decisions from separate listings by the same seller, five from a different seller handling similar items at similar "
             "prices and discounts, or no history. We scored one point for matching the recorded manual "
             "action (accept, decline or counter). An invalid reply earned zero.", 10.1, 13.6)
    y = h2(c, y - 10, f"Correct predictions on the same {n} offers")
    rows = []
    for key, m in models.items():
        a = m["arms"]
        delta = full["post_hoc_accept_reference"][key]["own_minus_constant"]["difference_pp"]
        rows.append([DISPLAY[key], *(rate(a[k]["correct"], n) for k in ("own5", "matched5", "none")),
                     f"{delta:+.1f} pts"])
    y = small_table(c, y, ["Model", "Actual seller's 5", "Similar seller's 5", "No history",
                            "Actual vs. always accept"], rows, [95, 101, 101, 96, 131])
    y = h2(c, y - 9, "Accuracy gain from using the actual seller's five examples")
    y = para(c, y, "Dots show the gain over a similar seller in percentage points. Lines show 95% intervals "
             "from resampling whole sellers, keeping each seller's three offers together.", 9.5, 13, MUTED)
    y = gain_plot(c, y - 11, models)
    y = h2(c, y - 5, "How does that compare with always accepting?")
    y = para(c, y, f"Human sellers accepted {baseline}, declined {actual['decline']} and countered "
             f"{actual['counter']} offers. Predicting accept every time therefore scores <b>{rate(baseline, n)}</b>. "
             "The last table column compares each model using the actual seller's history with this simple rule. "
             "We added this comparison after scoring.", 10.2, 13.6)
    refs = full["post_hoc_accept_reference"]
    best_key = max(models, key=lambda key: refs[key]["own_correct"])
    best = refs[best_key]
    all_span_zero = all(r["own_minus_constant"]["bootstrap_95_pp"][0] <= 0 <=
                        r["own_minus_constant"]["bootstrap_95_pp"][1] for r in refs.values())
    baseline_inference = ("Every model's 95% interval against always accepting includes zero."
                          if all_span_zero else "")
    y = para(c, y - 6, f"{DISPLAY[best_key]} scored {best['own_correct']}/{n}. It correctly identified "
             f"{best['non_accepts_correct']} declines or counters and missed {best['accepts_missed']} accepts. "
             f"Its net advantage was {comparison(best['own_minus_constant'])} points. "
             f"{baseline_inference}", 10.2, 13.6)
    finish_page(c, y)


def followup_page(c, full, small, source_files):
    runs = hosted.RUNS

    def source(path):
        data = read(path)
        source_files[str(path.relative_to(hosted.ROOT))] = digest(path)
        return data

    page_header(c, 2, "Does seeing more of the seller's history help?")
    rows = []
    claude_path = runs / "claude/history-length/results.json"
    claude = source(claude_path) if claude_path.is_file() else None
    if claude:
        if (claude["offers"], claude["sellers"], claude["received"], claude["valid"]) != (201, 67, 804, 804):
            raise ValueError("Incomplete Claude history comparison.")
        five, ten = (claude["correct"][k] for k in ("own5", "own10"))
        rows.append([DISPLAY[CLAUDE], rate(five, 201), rate(ten, 201),
                     comparison(claude["comparisons"]["own10_minus_own5"])])
    deepseek = None
    for provider in ("qwen", "kimi", "deepseek"):
        path = runs / "format-repair/history-length/results/direct" / provider / "67-sellers/results.json"
        if not path.is_file():
            continue
        d = source(path)
        if (d["offers"], d["sellers"]) != (201, 67):
            raise ValueError("Unexpected history-length cohort.")
        five, ten = (d["lengths"][k]["own"]["correct"] for k in ("5", "10"))
        if provider == "deepseek":
            deepseek = five, ten
        rows.append([DISPLAY[d["model"]], rate(five, 201), rate(ten, 201),
                     comparison(d["lengths"]["10"]["own_change_vs_five"])])
    y = 680
    if rows:
        y = para(c, y, "We tested five and ten earlier decisions on the <b>same 201 offers from 67 sellers</b> "
                 "with longer histories. Each row compares the same model and offers at both lengths. "
                 "Both columns use the actual seller's history.", 11.4, 15.3)
        y = small_table(c, y - 12, ["Model", "5 examples", "10 examples", "Gain in points (95% interval)"],
                        rows, [112, 112, 112, 188], (9, 10))
    if claude and deepseek:
        gap5 = claude["correct"]["own5"] - deepseek[0]
        gap10 = claude["correct"]["own10"] - deepseek[1]
        y = para(c, y - 6, f"<b>The model gap narrowed.</b> Claude led DeepSeek by {gap5} correct predictions "
                 f"with five examples and {gap10} with ten. Extra examples may make a seller's pattern easier "
                 "to infer. This comparison cannot establish why the models converged.", 10.3, 14)
    if claude:
        d = claude["comparisons"]
        y = para(c, y - 7, f"Claude also gained {d['matched10_minus_matched5']['difference_pp']:.1f} points "
                 "with five extra examples from a similar seller. The actual seller's advantage grew by "
                 f"{comparison(d['change_in_seller_specific_gain'])} points. That interval includes zero, so the "
                 "evidence for a larger seller-specific effect at ten is inconclusive. Astra and Luna have "
                 "no ten-example score on these 201 offers.", 10.3, 14)
    glm = runs / "format-repair/standalone-glm/history-length/results/direct32768/glm/10-sellers/results.json"
    if glm.is_file():
        data = source(glm)
        n = data["offers"]
        five, ten = data["lengths"]["5"]["own"], data["lengths"]["10"]["own"]
        y = h2(c, y - 10, f"GLM 5.3 Flash on a separate {n}-offer sample")
        y = para(c, y, f"Across {data['sellers']} sellers, GLM scored <b>{rate(five['correct'], n)}</b> with five examples "
                 f"and <b>{rate(ten['correct'], n)}</b> with ten. It returned {five['valid']}/{n} valid answers at five "
                 f"and {ten['valid']}/{n} at ten. The gain was {comparison(data['lengths']['10']['own_change_vs_five'])} points. "
                 "The small sample leaves considerable uncertainty.", 10.3, 14)
    if GLM in small["models"]:
        arms = small["models"][GLM]["arms"]
        y = para(c, y - 5, f"GLM also completed the {small['offers']}-offer subset of the main benchmark. "
                 f"It got {arms['own5']['correct']} right with actual history, {arms['matched5']['correct']} "
                 f"with similar history and {arms['none']['correct']} with no history.", 9.6, 13, MUTED)
    replication = runs / "original-five/replication/results.json"
    if replication.is_file():
        r = source(replication)
        bounds = [m["gain"]["difference_pp"] for m in r["models"].values()]
        y = h2(c, y - 10, "Does the five-example result repeat?")
        y = para(c, y, f"On {r['offers']:,} additional offers from {r['sellers']} different sellers, DeepSeek, Qwen "
                 f"and Kimi again did better with the actual seller's history. Gains over a similar seller ranged "
                 f"from {min(bounds):.1f} to {max(bounds):.1f} points. Always accepting got {r['actual']['accept']:,} "
                 "offers right. Qwen and Kimi narrowly exceeded that total, while DeepSeek fell below it.", 10.3, 14)
    if full["examples"]:
        y = h2(c, y - 10, "Two offers where seller history changed the answer")
        for ex in full["examples"][:2]:
            target = ex["target"]
            predicted = ex["predictions"]
            counts = ex["history"]["own5"]["action_counts"]
            y = para(c, y, f"<b>{price(target['offer'])} offered on a {price(target['ask'])} listing.</b> "
                     f"The actual seller had accepted {counts.get('accept', 0)} of five earlier offers. With "
                     f"that history {DISPLAY[ex['model']]} predicted {action(predicted['own5'])}. With similar "
                     f"history it predicted {action(predicted['matched5'])}. The seller chose "
                     f"<b>{action(ex['actual'], 'counter')}</b>.", 10.3, 14) - 4
        y = para(c, y, "Examples selected after scoring.", 9.1, 12, MUTED)
    y = h2(c, y - 9, "What this means for a seller assistant")
    y = para(c, y, "A seller could use the model to draft a reply for review. To test commercial value, "
             "randomize whether sellers see drafts and measure proceeds, sales and overrides. To test safety, "
             "measure unwanted acceptances and compliance with the seller's current instructions. Historical "
             "agreement alone cannot establish consent or revenue impact.", 10.3, 14)
    y = para(c, y - 8, "Public listings and different model interfaces limit generalization. A private seller sample would test it. "
             f'Data from <link href="{DATASET}" color="{BLUE}">Backus, Blake, Larsen and Tadelis</link>. '
             f'<link href="{REPO}" color="{BLUE}">Prompts, receipts and scoring code</link> accompany the results.',
             9.2, 12.5, MUTED)
    finish_page(c, y)


def build(full, small):
    if not full or not small or len(small["models"]) != 7:
        return
    out = hosted.RUNS / "original-five/hackathon"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "report.pdf"
    c = Canvas(str(path), pagesize=letter, pageCompression=1, invariant=True)
    c.setTitle("EbayBench | Can AI predict how a particular seller negotiates?")
    c.setAuthor("EbayBench")
    sources = {}
    primary_page(c, full)
    followup_page(c, full, small, sources)
    c.save()
    if len(PdfReader(path).pages) != 2:
        raise ValueError("Expected a two-page report.")
    with pdfium.PdfDocument(path) as doc:
        for i, page in enumerate(doc, 1):
            page.render(scale=1.35).to_pil().save(out / f"page-{i}.png")
    meta = {"full_models": list(full["models"]), "full_offers": full["offers"], "full_proofs": full["sources"],
            "nested_models": list(small["models"]), "nested_offers": small["offers"], "nested_proofs": small["sources"],
            "followup_results_sha256": sources}
    (out / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    from original_report import take
    build(take("deadline"), take("stage20"))
