"""Create the two-page available-data brief from the two completed, corrected common cohorts."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader
import pypdfium2 as pdfium

from analysis import digest
from deadline_brief import BLUE, MUTED, RULE, X, counts, example, h2, header, label, para
from hosted_brief import NAMES, small_table
import hosted
import format_lane
from format_comparison import read_summary
from grade_hosted import DIRECT_PANELS, EXTENDED_PANELS


def verified(folder, profile, plan, stage):
    data, proof = read_summary(folder, profile)
    if proof['cohort'] != stage or digest(plan) != proof['scoring_plan_sha256']:
        raise ValueError(f'Unverified scoring plan in {folder}.')
    expected = json.loads(plan.read_text())
    if set(data['models']) != set(expected['models']) or data['offers'] != len(expected['case_ids']):
        raise ValueError(f'Unexpected model or offer roster in {folder}.')
    for name in ('output_diagnostics.json', 'case_scores.csv'):
        if digest(folder / name) != proof['outputs_sha256'][name]:
            raise ValueError(f'Unverified source in {folder}: {name}')
    return data, json.loads((folder/'output_diagnostics.json').read_text())


def gain(model):
    return model['paired']['own5_minus_matched5']


def effect_text(e):
    lo,hi=e['bootstrap_95_pp']
    return f"{e['difference_pp']:+.1f} ({lo:+.1f}, {hi:+.1f})"


def forest(c,y,common,large):
    from math import ceil,floor
    all_stats=[gain(v) for summary in (common,large) for v in summary['models'].values()]
    lower=min(-5,10*floor(min(s['bootstrap_95_pp'][0] for s in all_stats)/10))
    upper=max(5,10*ceil(max(s['bootstrap_95_pp'][1] for s in all_stats)/10))
    left,right=X+105,552
    xp=lambda val:left+(right-left)*(val-lower)/(upper-lower)
    label(c,X,y,'Real seller minus similar seller (percentage points)',11,'Helvetica-Bold')
    c.setFillColor(HexColor(BLUE))
    c.circle(X+3,y-13,2.8,fill=1,stroke=0)
    label(c,X+10,y-16,'345 offers',8.5,'Helvetica-Bold',BLUE)
    c.setFillColor(HexColor('#85552A'))
    c.rect(X+75,y-15,4.6,4.6,fill=1,stroke=0)
    label(c,X+85,y-16,'2,934 different offers',8.5,'Helvetica-Bold','#85552A')
    y-=34
    bottom=y-18*(len(common['models'])-1)-6
    for val in sorted({lower,0,upper,*range(10*ceil(lower/10),upper,10)}):
        c.setStrokeColor(HexColor('#789087' if val==0 else RULE));c.setLineWidth(0.6)
        c.line(xp(val),bottom,xp(val),y+7)
        label(c,xp(val)+5,bottom-12,f'{val:+g}' if val else '0',8,color=MUTED,align='right')
    for i,(mid,m) in enumerate(common['models'].items()):
        row=y-18*i
        label(c,X,row-2,NAMES[mid],9.3,'Helvetica-Bold')
        for j,stats in enumerate((m,large['models'].get(mid))):
            if stats is None:continue
            point=gain(stats);lo,hi=point['bootstrap_95_pp'];cy=row+2-6*j
            color=HexColor(BLUE if j==0 else '#85552A')
            c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.2)
            c.line(xp(lo),cy,xp(hi),cy)
            c.line(xp(lo),cy-2,xp(lo),cy+2);c.line(xp(hi),cy-2,xp(hi),cy+2)
            if j==0:c.circle(xp(point['difference_pp']),cy,2.8,fill=1,stroke=0)
            else:c.rect(xp(point['difference_pp'])-2.3,cy-2.3,4.6,4.6,fill=1,stroke=0)
    return bottom-24


def accuracy_table(c, y, summary):
    rows = []
    for mid, model in summary['models'].items():
        effect = gain(model)
        rows.append((NAMES[mid], *(f"{model['arms'][a]['correct']:,}" for a in format_lane.ARMS),
                     effect_text(effect), f"{effect['fixed']:,} / {effect['spoiled']:,}"))
    return small_table(c,y,['Model','Real','Similar','None','Real minus similar (95% CI)','Fixed / spoiled'],
                       rows,[99,46,48,47,167,90])


def render(out,common,large,diagnostic,profile):
    common_n, large_n = len(common['models']), len(large['models'])
    total_sellers = common['sellers'] + large['sellers']
    total_offers = common['offers'] + large['offers']
    astra=common['models']['gpt-6.2-astra']; own=astra['arms']['own5']
    c=Canvas(str(out/'report.pdf'),pagesize=letter,pageCompression=1,invariant=True)
    c.setTitle('EbayBench | Can AI predict a particular seller?')
    c.setAuthor('EbayBench')
    header(c,1,total_sellers,total_offers)
    label(c,X,703,'Can AI predict a particular seller?',26,'Times-Bold')
    y=para(c,682,f"With five prior decisions from the real seller, Astra matched <b>{counts(own)} human actions "
           f"({own['accuracy_pct']:.1f}%)</b>. Its accuracy changed by <b>{gain(astra)['difference_pp']:+.1f} points</b> "
           f"against five examples from another seller, and by {astra['paired']['own5_minus_none']['difference_pp']:+.1f} "
           f"points against no history. All {common_n} models saw the same 345 offers. The {large_n} Modal models "
           "also saw 2,934 offers from different sellers.",11.3,15)
    y=h2(c,y-10,f'All {common_n} models on the same 345 offers')
    y=accuracy_table(c,y,common)
    y=para(c,y,"The first three numbers are correct actions out of 345. Fixed and spoiled count the offers where real "
           "history changed whether the model matched the seller. Invalid outputs count as wrong.",9.4,12.4,color=MUTED)
    y=forest(c,y-18,common,large)
    y=para(c,y,"Dots and squares show the change in accuracy when only the source of history changes. Lines are "
           "pointwise 95% intervals from resampling whole sellers. The large cohort contains different sellers. "
           "Compare models within the same cohort.",9.45,12.7)
    arms = [diagnostic['models'][model]['arms'][arm] for model in common['models'] for arm in format_lane.ARMS]
    invalid = sum(a['invalid'] for a in arms)
    replies = sum(a['n'] for a in arms)
    _, cap = format_lane.OPTIONS[profile]
    mode = 'direct answers requested' if profile == 'direct' else 'default reasoning'
    qualification = (' GLM missed the direct-answer development threshold.' if profile == 'direct' and large_n == 3 else '')
    y=para(c,y-8,f"All {large_n} Modal models shared one setting ({mode}, enforced schema, "
           f"{cap:,}-token allowance).{qualification} "
           f"Across all {common_n} models, {invalid:,} of {replies:,} replies were invalid and scored as wrong. "
           "Astra and Luna used their original isolated Codex sessions. Differences between deployed systems "
           "include their generation settings.",9.6,12.8)
    if y<48:raise ValueError(f'First page overflow: {y}')
    c.showPage();header(c,2,total_sellers,total_offers)
    label(c,X,703,'What the comparison tells us',24,'Times-Bold')
    y=para(c,684,"The model sees a real opening offer, its asking price and category. A <b>matched seller</b> is a different "
           "person whose earlier negotiations involved similar items, asking prices and discounts. The real and matched "
           "examples use identical wording. Each history was complete before the test offer and came from other listings. "
           "The objective grader checks the actual manual accept, decline or counter.",10.45,14.1)
    y=h2(c,y-8,f'The {large_n} Modal models on 2,934 additional offers')
    y=accuracy_table(c,y,large)
    y=para(c,y,"Each count is out of 2,934 offers from 978 sellers. All three conditions used the same target "
           "offers. This cohort comes from a prefix of the public source files.",9.2,12.2,color=MUTED)
    y=h2(c,y-8,'Five versus twenty prior decisions')
    row=[]
    for mid,m in large['models'].items():
        d=m['paired']['change_in_seller_specific_gain_20_minus_5']
        row.append((NAMES[mid],counts(m['arms']['own20']),counts(m['arms']['matched20']),effect_text(d)))
    y=small_table(c,y,['Model','Real 20','Similar 20','Change in seller-specific gain (95% CI)'],
                  row,[102,79,80,245])
    deep = large['strata']['deep']['offers']
    y=para(c,y,f"All {deep:,} offers in this comparison support both history lengths. The last column is the change "
           "in real-minus-similar accuracy from five examples to twenty on those same offers.",9.2,12.2,color=MUTED)
    y=h2(c,y-7,'Two real cases selected after scoring')
    for record in common['illustrations_selected_after_scoring'][:2]:
        y=example(c,y,record)
    y=h2(c,y-2,'What a research or product team could test next')
    y=para(c,y,"<b>Revenue.</b> Randomize suggested counteroffers in an opt-in study and measure proceeds, buyer response and "
           "seller overrides. <b>Consumer safety.</b> Measure false acceptance and whether an agent asks permission before a "
           "binding sale. This retrospective test measures behavioral agreement. A historical response cannot establish "
           "current consent or the financial outcome of an unmade offer.",9.8,13.2)
    y=para(c,y-6,'Source: Backus, Blake, Larsen and Tadelis (2020), QJE. Every receipt, target, counter-price metric, '
           'per-action breakdown and exclusion count is in the accompanying reproducibility package.',9,12,color=MUTED)
    if y<48:raise ValueError(f'Second page overflow: {y}')
    c.showPage();c.save()
    g=Canvas(str(out/'seller-history-gain.pdf'),pagesize=(612,220),invariant=True)
    chart_bottom=forest(g,196,common,large)
    label(g,X,chart_bottom-3,f'Modal setting: {mode}, {cap:,} output tokens. Pointwise 95% intervals resample sellers.',9,color=MUTED)
    g.showPage();g.save()
    with pdfium.PdfDocument(out/'seller-history-gain.pdf') as doc:
        doc[0].render(scale=2).to_pil().save(out/'seller-history-gain.png')
    if len(PdfReader(out/'report.pdf').pages)!=2:raise ValueError('Expected two pages.')


def publish(panel, panels, destination):
    profile = format_lane.selected(panel)
    if not profile:
        return
    root = hosted.RUNS / 'format-repair'
    inputs = root / 'results' / profile
    sources = [inputs / panels[stage][1] for stage in ('deadline', 'expanded')]
    if not all((folder / 'source_proof.json').is_file() for folder in sources):
        return
    common, diagnostic = verified(sources[0], profile, hosted.RUNS/'deadline'/panels['deadline'][0], 'deadline')
    large, _ = verified(sources[1], profile, hosted.RUNS/'expanded'/panels['expanded'][0], 'expanded')
    if (common['offers'], common['sellers'], large['offers'], large['sellers']) != (345, 115, 2934, 978):
        raise ValueError('Unexpected cohort sizes in corrected report.')
    source = dict(profile=profile, panel=panel, cohorts={
        str(folder.relative_to(hosted.ROOT)): digest(folder/'source_proof.json') for folder in sources})
    dest = root / destination
    if dest.exists():
        if json.loads((dest/'source.json').read_text()) != source:
            raise ValueError(f'Existing report uses a different set of sources: {dest}')
        return
    with TemporaryDirectory(dir=root) as tmp:
        out = Path(tmp)/'final'
        out.mkdir()
        render(out,common,large,diagnostic,profile)
        hosted.save(out/'source.json',source)
        out.rename(dest)


def main():
    publish('direct3', DIRECT_PANELS, 'final')
    publish('all', EXTENDED_PANELS, 'final-fallback')


if __name__=='__main__':
    main()
