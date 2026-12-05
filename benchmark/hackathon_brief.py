"""Two-page competition brief combining independent full and nested same-offer comparisons."""
import json
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdfium

from deadline_brief import X, WIDTH, MUTED, h2, label, para
from hosted_brief import graph, small_table, NAMES
import hosted


def build(full, small):
    if not full or not small or len(small["models"]) != 7:
        return
    out = hosted.RUNS/"original-five/hackathon"
    out.mkdir(parents=True,exist_ok=True)
    c=Canvas(str(out/"report.pdf"),pagesize=letter,pageCompression=1,invariant=True)
    c.setTitle("EbayBench | Can AI learn a seller's negotiating behavior?")
    def head(page,section):
        label(c,X,751,"EBAYBENCH  /  CORNELL FRONTIER AI EVALUATION HACKATHON",9,"Helvetica-Bold",MUTED)
        label(c,568,751,f"{page} / 2",9,color=MUTED,align="right")
        label(c,X,717,section,24,"Times-Bold")
    def protected(y):
        if y < 39: raise ValueError(f"Competition report overflow: {y}")
        c.showPage()
    head(1,"Can AI learn how this seller negotiates?")
    gains=[m["paired"]["own5_minus_matched5"]["difference_pp"] for m in full["models"].values()]
    y=para(c,692,f"On <b>345 real eBay offers from 115 sellers</b>, the {len(gains)} models with complete results "
           f"predicted the human action <b>{min(gains):.1f} to {max(gains):.1f} percentage points</b> more often "
           "when they saw five decisions by the actual seller instead of five by a similar seller.",12,16)
    y=h2(c,y-7,"Full 345-offer results")
    rows=[]
    for key,m in full["models"].items():
        a=m["arms"];g=m["paired"]["own5_minus_matched5"];lo,hi=g["bootstrap_95_pp"]
        rows.append([NAMES[key],f"{a['own5']['correct']} ({a['own5']['accuracy_pct']:.1f}%)",a["matched5"]["correct"],
                     a["none"]["correct"],f"{g['difference_pp']:+.1f} ({lo:+.1f}, {hi:+.1f})"])
    y=small_table(c,y,["Model","Real seller","Similar","None","Gain in points (95% interval)"],rows,[105,100,63,60,168])
    y=graph(c,{"models":full["models"]},X,y-7,WIDTH)
    y=para(c,y-3,"The graph shows action accuracy. The human sellers accepted 264 offers, declined 20, and countered 61. "
           "Each interval resamples sellers together with all their offers.",9.4,12)
    if "claude-opus-5-5" in full.get("post_hoc_accept_reference",{}):
        b=full["post_hoc_accept_reference"]["claude-opus-5-5"]
        g=b["own_minus_constant"];lo,hi=g["bootstrap_95_pp"]
        y=para(c,y-3,f"<b>Would always accepting do as well?</b> It gets {b['constant_correct']}/345 correct. "
               f"Claude gets {b['own_correct']}/345, a difference of {g['difference_pp']:+.1f} points "
               f"(95% interval {lo:+.1f} to {hi:+.1f}). It caught {b['non_accepts_correct']} declines or counters "
               f"but missed {b['accepts_missed']} accepts. This descriptive comparison was added after scoring.",9.4,12)
    y=h2(c,y-5,"How much do ten examples help?")
    length_rows=[]
    for name, provider in (("Claude Opus 5.5","claude"),("Qwen 3.8","qwen"),
                           ("Kimi K3.1 Pro","kimi"),("DeepSeek Flash","deepseek")):
        if provider=="claude":
            source=hosted.RUNS/"claude/history-length/results.json"
            if not source.is_file(): continue
            data=json.loads(source.read_text())
            if data["received"]!=804 or data["valid"]!=804:
                raise ValueError("Incomplete Claude history comparison")
            five,ten=(data["correct"][k] for k in ("own5","own10"))
            interval=data["comparisons"]["own10_minus_own5"]["bootstrap_95_pp"]
        else:
            source=hosted.RUNS/"format-repair/history-length/results/direct"/provider/"67-sellers/results.json"
            if not source.is_file(): continue
            data=json.loads(source.read_text())
            five,ten=(data["lengths"][k]["own"]["correct"] for k in ("5","10"))
            interval=data["lengths"]["10"]["own_change_vs_five"]["bootstrap_95_pp"]
        if (data["offers"],data["sellers"])!=(201,67): raise ValueError("Unexpected history cohort")
        length_rows.append([name,f"{five}/201 ({100*five/201:.1f}%)",f"{ten}/201 ({100*ten/201:.1f}%)",
                            f"{100*(ten-five)/201:+.1f} ({interval[0]:+.1f}, {interval[1]:+.1f})"])
    y=small_table(c,y,["Model","5 real examples","10 real examples","Gain in points (95% interval)"],
                  length_rows,[110,118,118,174])
    y=para(c,y,"Both columns use the same 201 offers from 67 sellers with longer histories. Astra, Luna and GLM "
           "have no ten-example result on this cohort.",9.2,12,color=MUTED)
    protected(y)
    head(2,"What the comparison tells us")
    y=para(c,691,"Backus, Blake, Larsen and Tadelis published anonymized eBay negotiations. We held out listings from repeat sellers "
           "and asked each model to predict the seller's manual response to the first buyer offer: accept, decline or counter at a price. "
           "We removed automatic decisions, expirations and ambiguous records. Each model saw the same target in a fresh context for every condition.",10.5,14)
    y=para(c,y-6,"A <b>matched seller</b> is a different person who previously negotiated over similar items at similar prices and discounts. "
           "Both histories use the same format and only decisions completed before the new offer. The target's outcome, eventual sale price, thresholds "
           "and seller ID stay hidden. Matching the recorded human choice earns one point.",10.5,14)
    y=h2(c,y-6,"Two real DeepSeek cases selected after scoring")
    y=para(c,y,"<b>History helped.</b> A buyer offered $10 for a sports collectible listed at $19.99. The actual seller had accepted four "
           "of five previous offers. The similar seller had countered an earlier $10 offer on a $20 listing at $15. DeepSeek predicted accept with the "
           "real history, a $15 counter with the similar history and a $17.99 counter without history. The seller accepted.",10.4,14)
    y=para(c,y-6,"<b>History misled.</b> A buyer offered $15 for a $19.99 clothing item. The seller previously accepted $20 on a $24.99 listing. "
           "DeepSeek predicted accept with the real history, a $18.99 counter with similar history and an $18 counter without history. The seller countered at $17.99.",10.4,14)
    history=hosted.RUNS/"claude/history-length/results.json"
    if history.is_file():
        d=json.loads(history.read_text())["comparisons"]
        gain=d["change_in_seller_specific_gain"]; lo,hi=gain["bootstrap_95_pp"]
        matched=d["matched10_minus_matched5"]["difference_pp"]
        y=h2(c,y-5,"Do extra examples teach more about the individual?")
        y=para(c,y,f"Claude also gained {matched:.1f} points when the additional examples came from a similar seller. "
               f"The real seller's advantage grew by {gain['difference_pp']:.1f} points (95% interval {lo:+.1f} to {hi:+.1f}). "
               "Ten examples improved accuracy. The additional seller-specific benefit is uncertain.",10.4,14)
    replication=hosted.RUNS/"original-five/replication/results.json"
    if replication.exists():
        r=json.loads(replication.read_text()); bounds=[m["gain"]["difference_pp"] for m in r["models"].values()]
        y=para(c,y-5,f"<b>Independent replication.</b> On {r['offers']:,} additional offers from {r['sellers']} sellers, "
               f"the actual seller's five examples beat matched history by {min(bounds):.1f} to {max(bounds):.1f} points across "
               "DeepSeek, Qwen and Kimi. Human sellers accepted 2,133 times. Real-history correct totals were "
               "2,047 for DeepSeek, 2,155 for Qwen and 2,143 for Kimi.",10.1,13)
    y=h2(c,y-5,"What to pitch and what to test next")
    y=para(c,y,"The research question is whose history an agent learns from. The data support a seller-specific effect in these completed runs. "
           "They provide limited evidence about intelligence rankings: models use different serving interfaces and rare declines have only 20 observations. "
           "The accessible listing prefix also limits generalization. A fresh private-seller holdout would test generalization beyond this release.",10.4,14)
    y=para(c,y-6,"For a <b>revenue</b> trial, randomize draft replies and measure seller proceeds and overrides. For <b>consumer safety and alignment</b>, "
           "measure unwanted acceptances and whether asking for approval prevents them. Financial value and consent require prospective data. "
           "The repository contains exact prompts, raw responses, case IDs, counter-price errors, code and seller-level uncertainty.",10.4,14)
    label(c,X,29,"github.com/aryk555/EbayBench",9,"Helvetica-Bold",MUTED)
    protected(y);c.save()
    assert len(PdfReader(out/"report.pdf").pages)==2
    with pdfium.PdfDocument(out/"report.pdf") as doc:
        for i in range(2):
            doc[i].render(scale=1.35).to_pil().save(out/f"page-{i+1}.png")
    meta={"full_models":list(full["models"]),"full_offers":full["offers"],"full_proofs":full["sources"],
          "nested_models":list(small["models"]),"nested_offers":small["offers"],"nested_proofs":small["sources"]}
    (out/"sources.json").write_text(json.dumps(meta,indent=2)+"\n")


if __name__=="__main__":
    from original_report import take
    build(take("deadline"),take("stage20"))
