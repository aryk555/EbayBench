"""Graph the paired history-length comparison once all three models finish a checkpoint."""
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdfium

import history_curve as experiment
import hosted
from deadline_brief import label, para

MODELS = {"deepseek": ("DeepSeek Flash", "#17634E"), "qwen": ("Qwen 3.8", "#375EA1"),
          "kimi": ("Kimi K3.1 Pro", "#A15327")}
ROOT = experiment.BASE


def checked(sellers):
    panel = {}
    for model in MODELS:
        folder = ROOT / "results/direct" / model / f"{sellers}-sellers"
        file = folder / "results.json"
        if not file.is_file():
            return None
        row = json.loads(file.read_text())
        if (row["profile"], row["sellers"], row["offers"], row["predictions"]) != ("direct", sellers, 3*sellers, 24*sellers):
            raise ValueError("Unexpected comparison cohort.")
        receipts = row["raw_receipts_sha256"]
        if len(receipts) != (2 if sellers == 10 else 14):
            raise ValueError("Wrong number of receipt batches.")
        for i, expected in enumerate(receipts):
            raw = ROOT / "predictions/direct" / model / f"batch-{i:02d}/predictions.jsonl"
            if hosted.digest(raw) != expected:
                raise ValueError("Prediction archive changed after grading.")
        panel[model] = row
    return panel


def draw(c, panel, left, bottom, width, height, gain):
    vals = {}
    for model, row in panel.items():
        vals[model] = [row["lengths"][str(k)]["seller_gain"]["difference_pp"] if gain else
                       100*row["lengths"][str(k)]["own"]["correct"]/row["offers"] for k in experiment.LENGTHS]
    from math import ceil, floor
    low = min(0, 10*floor(min(min(v) for v in vals.values()) / 10)) if gain else 0
    high = max(10, 10*ceil(max(max(v) for v in vals.values()) / 10)) if gain else 100
    ypos = lambda value: bottom + height*(value-low)/(high-low)
    for value in sorted({low, (low+high)/2, high, 0}):
        y = ypos(value)
        c.setStrokeColor(HexColor("#DFE6E4")); c.setLineWidth(.6); c.line(left,y,left+width,y)
        label(c,left-6,y-3,f"{value:g}",7.8,color="#52645F",align="right")
    xs = [left + width*i/3 for i in range(4)]
    for x,k in zip(xs,experiment.LENGTHS):
        label(c,x+2,bottom-13,str(k),8,color="#52645F",align="right")
    for model, series in vals.items():
        color = HexColor(MODELS[model][1]);c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.5)
        for i in range(3): c.line(xs[i],ypos(series[i]),xs[i+1],ypos(series[i+1]))
        for x,v in zip(xs,series): c.circle(x,ypos(v),2.5,stroke=0,fill=1)


def report(sellers):
    panel = checked(sellers)
    if panel is None:
        return
    out = ROOT / "summary" / f"{sellers}-sellers"
    out.mkdir(parents=True,exist_ok=True)
    c = Canvas(str(out/"report.pdf"),pagesize=letter,invariant=True,pageCompression=1)
    c.setTitle("How much seller history helps")
    label(c,45,739,"How much seller history helps",26,"Times-Bold")
    label(c,45,714,f"{3*sellers} real offers  /  {sellers} sellers  /  3 Modal models",11,"Helvetica-Bold")
    para(c,690,"Each model predicted the same three offers per seller at every length. The ten-example prompt adds five "
         "older decisions to the original five. The fifteen- and twenty-example prompts keep adding older decisions "
         "from that same person. We repeated this with one comparable seller per offer.",10.8,14.5)
    for i,(name,color) in enumerate(MODELS.values()):
        x=47+i*148;c.setFillColor(HexColor(color));c.circle(x,620,3.2,fill=1,stroke=0);label(c,x+9,617,name,9.8)
    label(c,47,585,"Correct with real seller history (%)",12,"Helvetica-Bold")
    label(c,321,585,"Real minus similar seller (points)",12,"Helvetica-Bold")
    draw(c,panel,68,430,198,127,False);draw(c,panel,344,430,199,127,True)
    label(c,194,397,"Past decisions shown",9,color="#52645F");label(c,366,397,"",9)
    label(c,45,354,"Did longer history make the seller's identity more informative?",15,"Times-Bold")
    widths=[45,197,315,442]
    for x,t in zip(widths,("Model","10 minus 5","15 minus 5","20 minus 5")): label(c,x,329,t,10,"Helvetica-Bold")
    for i,(model,r) in enumerate(panel.items()):
        y=305-i*23
        label(c,widths[0],y,MODELS[model][0],10,"Helvetica-Bold")
        for x,k in zip(widths[1:],(10,15,20)):
            stat=r["lengths"][str(k)]["gain_change_vs_five"]
            lo,hi=stat["bootstrap_95_pp"]
            label(c,x,y,f'{stat["difference_pp"]:+.1f} ({lo:+.1f}, {hi:+.1f})',9.2)
    y=para(c,226,"The table shows the change in the real seller's advantage over a similar seller, in percentage points. "
           "Parentheses show 95% pointwise intervals from resampling entire sellers. An interval crossing zero leaves "
           "open the possibility that more examples helped or hurt.",10.5,14)
    valid=sum(a[k]["valid"] for r in panel.values() for a in r["lengths"].values() for k in ("own","matched"))
    total=3*24*sellers
    para(c,y-17,f"Output validity was {valid:,}/{total:,}. Each price and category matched the original test. "
         "Each of the eight offer-condition pairs had an independent call. Every invalid decision counted as wrong. "
         "These results describe repeat sellers with at least twenty eligible examples and the same comparison seller "
         "available at all four lengths.",10.2,14)
    c.showPage();c.save()
    with pdfium.PdfDocument(out/"report.pdf") as doc:
        doc[0].render(scale=2).to_pil().save(out/"history-length.png")


if __name__ == "__main__":
    for n in (10,67):
        report(n)
