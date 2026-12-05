"""Create a two-page research brief and standalone accuracy graph from a scored deadline cohort."""
import argparse
import json
from pathlib import Path
import pypdfium2 as pdfium
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from pypdf import PdfReader

INK = "#182D35"
BLUE = "#17624F"
AMBER = "#A15B16"
MUTED = "#455B65"
RULE = "#CFD9D7"
X = 44
RIGHT = 568
WIDTH = RIGHT - X
ARMS = (('own5', 'Real seller'), ('matched5', 'Similar seller'), ('none', 'No history'))
NAMES = {'gpt-6.2-astra': 'Astra', 'gpt-5.6-luna': 'Luna'}


def label(c, x, y, txt, size=9.4, font='Helvetica', color=INK, align='left'):
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    if align == 'right':
        c.drawRightString(x, y, str(txt))
    else:
        c.drawString(x, y, str(txt))


def para(c, y, html, size=10.3, lead=14.2, color=INK, width=WIDTH, x=X):
    obj = Paragraph(html, ParagraphStyle('copy', fontName='Helvetica', fontSize=size,
                                         leading=lead, textColor=HexColor(color)))
    _, h = obj.wrap(width, 1000)
    obj.drawOn(c, x, y-h)
    return y-h


def header(c, page, sellers, offers):
    label(c, X, 754, 'EBAYBENCH  /  SELLER BEHAVIOR', 9, 'Helvetica-Bold', BLUE)
    label(c, RIGHT, 754, f'{sellers} sellers   /   {offers} held-out offers', 9, color=MUTED, align='right')
    c.setStrokeColor(HexColor(RULE))
    c.line(X, 742, RIGHT, 742)
    c.line(X, 43, RIGHT, 43)
    label(c, X, 26, 'Cornell Frontier AI Evals hackathon  |  December 2026', 8, color=MUTED)
    label(c, RIGHT, 26, f'{page} / 2', 8, color=MUTED, align='right')


def h2(c, y, txt):
    label(c, X, y-13, txt, 14, 'Helvetica-Bold', BLUE)
    return y-21


def chart(c, summary, x, y, width):
    """Draw one common, zero-based accuracy axis and a point for each model and history."""
    models = list(summary['models'])
    colors = (BLUE, AMBER)
    left = x + 84
    axis_width = width - 108
    for value in (0, 25, 50, 75, 100):
        tick = left + axis_width * value / 100
        c.setStrokeColor(HexColor(RULE))
        c.line(tick, y-12, tick, y-113)
        label(c, tick-8, y-127, str(value)+'%', 8, color=MUTED)
    for j, (arm, name) in enumerate(ARMS):
        row = y-27-34*j
        label(c, x, row-3, name, 10, 'Helvetica-Bold' if arm=='own5' else 'Helvetica')
        for i, model in enumerate(models):
            value = summary['models'][model]['arms'][arm]['accuracy_pct']
            pos = left + axis_width * value / 100
            vertical = row + (4 if i==0 else -4)
            c.setFillColor(HexColor(colors[i % len(colors)]))
            if i==0:
                c.circle(pos, vertical, 3.6, fill=1, stroke=0)
            else:
                c.rect(pos-3.0, vertical-3.0, 6, 6, fill=1, stroke=0)
    for i, model in enumerate(models):
        xx = left + i*105
        c.setFillColor(HexColor(colors[i % len(colors)]))
        if i==0:
            c.circle(xx, y+6, 3.6, fill=1, stroke=0)
        else:
            c.rect(xx-3, y+3, 6, 6, fill=1, stroke=0)
        label(c, xx+9, y+3, NAMES.get(model,model), 9)
    return y-139


def counts(stats):
    return f"{stats['correct']}/{stats['total']}"


def pair(row):
    lo, hi = row['bootstrap_95_pp']
    return f"{row['difference_pp']:+.1f} points (95% interval {lo:+.1f} to {hi:+.1f})"


def price(v):
    return f'${v:,.2f}'


def action(r, k='counter_price'):
    if r['action']=='counter':
        return 'counter at ' + price(r[k])
    return r['action']


def example(c, y, record):
    target = record['target']
    forecast = record['predictions']
    real = record['history']['own5']['nearest_historical_offer_fraction']
    other = record['history']['matched5']['nearest_historical_offer_fraction']
    k = escape(record['kind'])
    y = para(c,y,f"<b>History {k}.</b> {escape(target['category'])}. The buyer offered {price(target['offer'])} on a "
             f"{price(target['ask'])} listing. At the nearest past offer-to-ask ratio, the real seller chose "
             f"{action(real,'counter')} ({price(real['offer'])} on {price(real['ask'])}) and the similar seller chose "
             f"{action(other,'counter')} ({price(other['offer'])} on {price(other['ask'])}).",10.1,13.5)
    model = NAMES.get(record['model'],record['model'])
    return para(c,y-3,f"{model} predicted <b>{action(forecast['own5'])}</b> with the real seller, "
                f"{action(forecast['matched5'])} with the similar seller and {action(forecast['none'])} with no history. "
                f"The seller chose <b>{action(record['actual'],'counter')}</b>.",10.1,13.5)-12


def publish(out):
    s = json.loads((out / 'results.json').read_text())
    m = s['models']
    focal = s['primary_model'] if s['primary_model'] in m else next(iter(m))
    f = m[focal]
    c = Canvas(str(out / 'report.pdf'), pagesize=letter, pageCompression=1)
    c.setTitle('Can AI predict this eBay seller?')
    c.setAuthor('EbayBench')
    header(c,1,s['sellers'],s['offers'])
    label(c,X,701,'Can AI predict this eBay seller?',28,'Times-Bold')
    own = f['arms']['own5']
    d = f['paired']['own5_minus_matched5']
    interval = d['bootstrap_95_pp']
    lead = (f"With five examples from the actual seller, <b>{NAMES.get(focal,focal)} matched "
            f"{counts(own)} human decisions ({own['accuracy_pct']:.1f}%)</b>. Its advantage over a similar seller's "
            f"history was <b>{pair(d)}</b>.")
    y = para(c,683,lead,13,17)
    if interval[0] <= 0 <= interval[1]:
        interpretation = 'This sample leaves open whether seller identity helps on average.'
    elif interval[0]>0:
        interpretation = 'Seller identity improved predictions in this sample.'
    else:
        interpretation = "The similar seller's history performed better in this sample."
    y = para(c,y-5,interpretation,10,13.5,color=MUTED)
    y = h2(c,y-10,'Action accuracy')
    y = chart(c,s,X,y-13,WIDTH)
    xs=[X,174,259,344,435,RIGHT]
    for x, name in zip(xs,('Model','Real seller','Similar seller','No history','Fixes','Spoils')):
        label(c,x,y-7,name,9,'Helvetica-Bold',MUTED,'right' if x==RIGHT else 'left')
    for model, result in m.items():
        y-=20
        a, g = result['arms'], result['paired']['own5_minus_matched5']
        values=(NAMES.get(model,model),*(counts(a[key]) for key,_ in ARMS),g['fixed'],g['spoiled'])
        for x, v in zip(xs,values):
            label(c,x,y-7,v,10,align='right' if x==RIGHT else 'left')
    y=para(c,y-19,'Counts are correct / tested. A fix is an offer only the real-history condition got right. '
           'A spoil is an offer only the similar-history condition got right.',9.1,12,color=MUTED)
    for model,result in m.items():
        a=result['arms']['own5']
        g=result['paired']
        y=para(c,y-8,f"<b>{model}</b> scored {a['gap_to_recorded_actions_pp']:.1f} points below perfect agreement "
               f"with the human record. Real minus similar was {pair(g['own5_minus_matched5'])}. "
               f"Real minus no history was {pair(g['own5_minus_none'])}.",9.9,13)
    if len(m)==2:
        cross=next(r for r in s['cross_model'] if r['metric']=='gain5')
        y=para(c,y-8,f"The difference between the models' real-minus-similar gains "
               f"({NAMES.get(cross['left'],cross['left'])} minus {NAMES.get(cross['right'],cross['right'])}) "
               f"was {pair(cross)}. Two model versions cannot establish a general relationship with intelligence.",
               9.7,12.9)
    act=s['actual_counts']
    y=para(c,y-9,f"The sellers accepted {act.get('accept',0)}, declined {act.get('decline',0)} and countered "
           f"{act.get('counter',0)} times. Intervals use {s['bootstrap_draws']:,} bootstrap draws that keep each "
           "seller's offers together.",9.3,12.7,color=MUTED)
    if y<51:
        raise ValueError(f'Page one text overflows: {y:.1f}')
    c.showPage()

    header(c,2,s['sellers'],s['offers'])
    label(c,X,706,'Inside the test',26,'Times-Bold')
    y=para(c,686,"Each model saw the asking price, first buyer offer and item category in a fresh context. "
           "A <b>matched seller</b> is someone else who had negotiated in the same category at similar prices "
           "and offer-to-ask ratios. Both histories contained five earlier decisions on separate listings. "
           "The model saw identical instructions and no label identifying whose history it received.",10.6,14.3)
    y=h2(c,y-11,'Counteroffers')
    for model,result in m.items():
        a=result['arms']['own5']
        ctr=a['by_actual_action']['counter']
        x=a['counter_prices']['conditional']
        error='No median is available.' if x['n']==0 else (f"Median error was {x['median_abs_pct_ask']:.1f}% "
              f"of asking price on those {x['n']} counters.")
        shared=a['counter_prices']['shared_5']
        if shared['n']:
            errs=', '.join(f"{result['arms'][arm]['counter_prices']['shared_5']['median_abs_pct_ask']:.1f}%" for arm,_ in ARMS)
            common=f"On the same {shared['n']} true counters called by all three conditions, the medians "
            common+=f"for real, similar and no history were {errs}."
        else:
            common='There were no real counters called in all three conditions.'
        y=para(c,y,f"<b>{NAMES.get(model,model)}</b> with real history identified {counts(ctr)} true counters. "
               f"{error} {common}",9.9,13.1)-5
    y=h2(c,y-3,'Real offers selected after scoring')
    for ex in s['illustrations_selected_after_scoring'][:2]:
        y=example(c,y,ex)
    y=h2(c,y-1,'What the benchmark can tell researchers')
    y=para(c,y,"Swapping only the source of the history tests whether the agent can distinguish two similar sellers. "
           "Archived replies can reflect item details and private motives the model never sees. The source is public "
           "and this cohort comes from a file prefix, limiting claims about generalization.",10.1,13.5)
    y=para(c,y-7,"<b>Next trial.</b> A separate frame of 978 sellers has 2,934 test offers. Each model would make "
           "9,204 predictions across the three five-example conditions and two extra 20-example conditions for "
           "201 history-rich offers. Comparing six versions on those offers would require 55,224 predictions.",10.1,13.5)
    y=para(c,y-7,"<b>Revenue and consumer safety.</b> Correctly identifying a seller's likely counter can improve "
           "a draft quote. Profit needs a prospective trial. For alignment, test whether an agent follows a seller's "
           "current minimum price and asks for approval when it conflicts with past behavior.",10.1,13.5)
    y=para(c,y-8,'Source: <link href="https://www.nber.org/research/data/best-offer-sequential-bargaining">'
           'Backus, Blake, Larsen and Tadelis, eBay Best Offer Sequential Bargaining</link>. '
           'Per-action recalls, counter-price denominators, anonymized cases and the paired intervals are in report.md.',
           8.8,11.4,color=MUTED)
    if y<50:
        raise ValueError(f'Page two text overflows: {y:.1f}')
    c.showPage()
    c.save()

    g=Canvas(str(out/'accuracy.pdf'),pagesize=(550,225),pageCompression=1)
    g.setTitle('Action accuracy by history source')
    label(g,18,198,'Action accuracy by history source',16,'Helvetica-Bold')
    chart(g,s,18,164,514)
    label(g,18,16,f"{s['sellers']} sellers, {s['offers']} held-out offers per condition. Higher is closer to the recorded human decisions.",
          8.4,color=MUTED)
    g.showPage()
    g.save()
    pages=PdfReader(out/'report.pdf').pages
    if len(pages)!=2 or any(not p.extract_text().strip() for p in pages):
        raise ValueError('PDF read-back failed')
    with pdfium.PdfDocument(out/'accuracy.pdf') as graph:
        graph[0].render(scale=2).to_pil().save(out/'accuracy.png')
    with pdfium.PdfDocument(out/'report.pdf') as verify:
        for page in verify:
            raster = page.render(scale=1).to_pil().convert('L')
            if raster.getextrema()[0] >= 128:
                raise ValueError('Rendered report page has no visible text.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scored_dir',type=Path)
    publish(parser.parse_args().scored_dir)
