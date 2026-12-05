"""Render the preregistered four-model cohort or two-model expanded cohort into two pages."""
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdfium

import deadline_brief as brief
from deadline_brief import ARMS, BLUE, INK, MUTED, RIGHT, RULE, WIDTH, X, counts, header, h2, label, para

NAMES = {**brief.NAMES, 'deepseek-ai/DeepSeek-V4.1-Flash-1017': 'DeepSeek Flash',
         'Qwen/Qwen3.8-2.4T-A95B': 'Qwen 3.8', 'moonshotai/Kimi-K3.1-Pro': 'Kimi K3.1 Pro',
         'zai-org/GLM-5.3-Flash': 'GLM 5.3 Flash'}
COLORS = ('#1F634B','#98601E','#466A95')
brief.NAMES.update(NAMES)


def graph(c,s,x,y,w):
    models=s['models']
    left=x+102
    width=w-121
    for i,(_arm,name) in enumerate(ARMS):
        p=left+i*118
        c.setFillColor(HexColor(COLORS[i]))
        c.circle(p,y+5,3.4,stroke=0,fill=1)
        label(c,p+7,y+2,name,8.5)
    row_height=25 if len(models)>4 else 29
    height=row_height*len(models)
    for tick in [0,25,50,75,100]:
        p=left+width*tick/100
        c.setStrokeColor(HexColor(RULE))
        c.line(p,y-9,p,y-9-height)
        label(c,p-6,y-22-height,f'{tick}%',8,color=MUTED)
    for i,(model,m) in enumerate(models.items()):
        h=y-24-row_height*i
        label(c,x,h-3,NAMES[model],10,'Helvetica-Bold')
        for j,(arm,_) in enumerate(ARMS):
            val=m['arms'][arm]['accuracy_pct']
            p=left+width*val/100
            c.setFillColor(HexColor(COLORS[j]))
            c.circle(p,h+6-6*j,2.9,fill=1,stroke=0)
    return y-33-height


def small_table(c,y,columns,rows,widths,sizes=(8.25,9)):
    xs=[X+sum(widths[:i]) for i in range(len(widths))]
    for x,name in zip(xs,columns):
        label(c,x,y-9,name,sizes[0],'Helvetica-Bold',MUTED)
    y-=16
    for row in rows:
        for i,(x,v) in enumerate(zip(xs,row)):
            label(c,x,y-7,v,sizes[1],'Helvetica-Bold' if i==0 else 'Helvetica')
        y-=15
    return y-4


def emit_graph(out,s):
    g=Canvas(str(out/'accuracy.pdf'),pagesize=(560,73+29*len(s['models'])+60))
    top=g._pagesize[1]
    label(g,20,top-24,'Action accuracy by history source',17,'Helvetica-Bold')
    graph(g,s,20,top-51,520)
    label(g,20,12,f"{s['offers']:,} held-out offers from {s['sellers']:,} sellers. Accuracy includes invalid terminal outputs.",
          8.4,color=MUTED)
    g.showPage()
    g.save()
    with pdfium.PdfDocument(out/'accuracy.pdf') as doc:
        doc[0].render(scale=2).to_pil().save(out/'accuracy.png')


def plus(x):
    return 'n/a' if x is None else f'{x:+.1f}'


def publish(out,stage,diag,configuration=None):
    s=json.loads((out/'results.json').read_text())
    primary=s['primary_model']
    models=s['models']
    m=models[primary]
    main=m['paired']['own5_minus_matched5']
    own=m['arms']['own5']
    c=Canvas(str(out/'report.pdf'),pagesize=letter,pageCompression=1)
    c.setTitle('Can AI predict this eBay seller?')
    c.setAuthor('EbayBench')
    header(c,1,s['sellers'],s['offers'])
    if configuration:
        label(c,X,730,configuration.split('. ')[0],8,color=MUTED)
    label(c,X,705,'Can AI predict this eBay seller?',28,'Times-Bold')
    lo,hi=main['bootstrap_95_pp']
    verdict=('The interval includes zero.' if lo<=0<=hi else
             'Accuracy improved on this cohort.' if lo>0 else 'Accuracy fell on this cohort.')
    y=para(c,685,f"Given five decisions by the real seller, <b>{NAMES[primary]} predicted {counts(own)} "
           f"actions correctly ({own['accuracy_pct']:.1f}%)</b>. Using the real seller's history changed accuracy "
           f"by <b>{main['difference_pp']:+.1f} percentage points</b> versus a similar seller "
           f"(95% interval {lo:+.1f} to {hi:+.1f}). {verdict}",12.4,16.3)
    y=h2(c,y-12,'Action accuracy')
    y=graph(c,s,X,y-12,WIDTH)
    rows=[]
    for name,model in models.items():
        arms=model['arms']
        p=model['paired']
        d=p['own5_minus_matched5']
        rows.append((NAMES[name],*(counts(arms[a]) for a,_ in ARMS),plus(d['difference_pp']),
                     plus(p['own5_minus_none']['difference_pp']),f"{d['fixed']} / {d['spoiled']}"))
    y=small_table(c,y,['Model','Real','Similar','None','Real - similar','Real - none','Fix / spoil'],rows,[94,66,66,66,78,75,72])
    y=para(c,y,"Counts are correct / tested. Differences are percentage points. A fix or spoil is a change in whether "
           "the model got the offer right when it saw the real seller's history in place of the similar seller's.",
           9.4,12.8,color=MUTED)
    y=h2(c,y-9,'How often did each model return a usable answer?')
    rows=[]
    for name,d in diag['models'].items():
        a=d['arms']
        v=d['paired_valid_sensitivity']['own5_minus_matched5']
        values=[f"{a[k]['valid']}/{a[k]['n']}" for k,_ in ARMS]
        limits=[str(a[k]['invalid_finish_reasons'].get('length',0)) for k,_ in ARMS]
        caps=' / '.join(limits) if 'not disclosed' not in a['own5']['finish_reasons'] else 'See receipt'
        rows.append((NAMES[name],*values,caps,f"{plus(v['difference_pp'])} ({v['valid_exact_pairs']})"))
    y=small_table(c,y,['Model','Real valid','Similar valid','None valid','Cap failures R/S/N','Valid-pair gain (n)'],
                  rows,[94,66,66,66,114,100],(8,8.9))
    y=para(c,y,"Strict accuracy scores invalid outputs as wrong. Cap failures are invalid returns where the provider "
           "reported a length limit. The post-hoc valid-pair gain includes only offers with usable real and similar "
           "answers. Output completion and differences in behavior can both affect strict scores.",9.6,13)
    y=para(c,y-6,f"The human sellers accepted {s['actual_counts'].get('accept',0)}, declined "
           f"{s['actual_counts'].get('decline',0)} and countered {s['actual_counts'].get('counter',0)} times. "
           f"Intervals resample whole sellers ({s['bootstrap_draws']:,} draws). Model families and serving interfaces "
           "differ, so their comparison cannot isolate an effect of intelligence.",9.4,12.5,color=MUTED)
    if y<50:
        raise ValueError(f'Page one overflow: {y}')
    c.showPage()

    header(c,2,s['sellers'],s['offers'])
    label(c,X,705,'What the models saw',26,'Times-Bold')
    y=para(c,685,"Each model saw the asking price, opening offer and item category. A <b>matched seller</b> is a "
           "different person who had negotiated in the same category at similar asking prices and offer-to-ask ratios. "
           "Histories used earlier, completed decisions on separate listings. Each attempt received a fresh context "
           "with the history source hidden.",10.4,14)
    y=h2(c,y-9,'Pricing the counteroffer')
    rows=[]
    for name,model in models.items():
        a=model['arms']['own5']
        shared=a['counter_prices']['shared_5']['n']
        def err(v):
            return 'n/a' if v is None else f'{v:.1f}%'
        errors=[err(model['arms'][arm]['counter_prices']['shared_5']['median_abs_pct_ask']) for arm,_ in ARMS]
        rows.append((NAMES[name],counts(a['by_actual_action']['counter']),
                    err(a['counter_prices']['conditional']['median_abs_pct_ask']),str(shared),' / '.join(errors)))
    y=small_table(c,y,['Model','True counters found','Own error','Shared n','Shared error, real / similar / none'],rows,
                  [95,103,72,65,159],(8,9))
    y=para(c,y,'Errors are median absolute price differences as a percentage of asking price. Shared offers are true '
           'counters that all three conditions called correctly for that model.',9.2,12.2,color=MUTED)
    y=h2(c,y-8,'Two real offers, selected after scoring')
    for ex in s['illustrations_selected_after_scoring'][:2]:
        y=brief.example(c,y,ex)
    y=h2(c,y-1,'What to test next')
    if stage=='expanded':
        deep=s['strata'].get('deep',{}).get('offers',0)
        effects=', '.join(f"{NAMES[n]} {v['paired']['change_in_seller_specific_gain_20_minus_5']['difference_pp']:+.1f}"
                          for n,v in models.items())
        scope=f"On {deep} offers with 20 earlier examples, the change in real-minus-similar gain from 5 to 20 was {effects} points. "
    else:
        scope="A separate frame contains 978 sellers, 2,934 targets and 201 targets eligible for 20 examples. "
    y=para(c,y,scope+"The data are public, and the available listings come from a file prefix. A replication on fresh "
           "private data could test whether the model generalizes to new sellers.",9.8,13.2)
    y=para(c,y-6,"<b>Revenue.</b> Test whether seller-specific counter drafts improve realized proceeds in a prospective "
           "trial. <b>Consumer safety and alignment.</b> Give sellers a current price floor and approval rules. Test "
           "whether the agent respects those instructions when they conflict with past decisions.",9.8,13.2)
    y=para(c,y-7,'Source: <link href="https://www.nber.org/research/data/best-offer-sequential-bargaining">Backus, Blake, '
           'Larsen and Tadelis, eBay Best Offer Sequential Bargaining</link>. Full model IDs, action recall, intervals, '
           'completion reasons and examples are included in report.md, results.json and output_diagnostics.json.',8.5,11.3,color=MUTED)
    if y<50:
        raise ValueError(f'Page two overflow: {y}')
    c.showPage()
    c.save()
    emit_graph(out,s)
    with pdfium.PdfDocument(out/'report.pdf') as doc:
        if len(doc)!=2:
            raise ValueError('Expected exactly two report pages.')
        for page in doc:
            rendered=page.render(scale=1).to_pil().convert('L')
            if rendered.getextrema()[0]>=128:
                raise ValueError('Blank rendered page.')
