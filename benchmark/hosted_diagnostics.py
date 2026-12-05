"""Post-hoc diagnostics for terminal output failures on a fully scored common cohort."""
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np

import analysis


def conditional(rows, left, right, draws, seed):
    """Among pairs with both outputs schema-valid, resample whole prespecified sellers."""
    groups = defaultdict(lambda: defaultdict(lambda: np.zeros(2, dtype=int)))
    n = hits_l = hits_r = 0
    for target in rows.values():
        if left not in target or right not in target:
            continue
        l, r = target[left], target[right]
        sums = groups[l['stratum']][l['seller']]
        if 'invalid' in (l['predicted'], r['predicted']):
            continue
        hl, hr = int(l['correct']), int(r['correct'])
        n += 1
        hits_l += hl
        hits_r += hr
        sums += [hl - hr, 1]
    result = dict(valid_exact_pairs=n, correct_left=hits_l, correct_right=hits_r,
                  sellers_with_valid_pairs=sum(v[1]>0 for g in groups.values() for v in g.values()))
    result['sellers_with_valid_pairs'] = int(result['sellers_with_valid_pairs'])
    if n:
        rng = np.random.default_rng(seed)
        total = np.zeros((draws,2),dtype=float)
        for g in groups.values():
            data, freq = np.unique(list(g.values()),axis=0,return_counts=True)
            total += rng.multinomial(len(g),freq/freq.sum(),size=draws) @ data
        keep=total[:,1]>0
        diffs=100*total[keep,0]/total[keep,1]
        result.update(difference_pp=100*(hits_l-hits_r)/n, bootstrap_95_pp=np.quantile(diffs,[.025,.975]).tolist(),
                      draws_with_at_least_one_pair=int(keep.sum()))
    else:
        result.update(difference_pp=None,bootstrap_95_pp=None,draws_with_at_least_one_pair=0)
    return result


def produce(folder, summary, model_files):
    spec = ('Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. '
            'Dropping cases based on model output changes the population. The strict preregistered scores remain primary.')
    all_rows = defaultdict(dict)
    with (folder/'case_scores.csv').open() as f:
        for r in csv.DictReader(f):
            all_rows[r['model']][r['request']] = r
    result = {'interpretation':spec,'models':{}}
    for model,file in model_files.items():
        model_rows=all_rows[model]
        arms=defaultdict(lambda: {'n':0,'valid':0,'invalid':0,'finish_reasons':Counter(),
                                  'invalid_finish_reasons':Counter()})
        by_case=defaultdict(dict)
        for rec in analysis.lines(file):
            r=model_rows[rec['request']]
            arm=r['condition']
            by_case[r['case']][arm]=r
            d=arms[arm]
            d['n']+=1
            valid=r['predicted']!='invalid'
            d['valid' if valid else 'invalid']+=1
            reason='not disclosed'
            body=rec.get('provider_body')
            if isinstance(body,str):
                try:
                    provider=json.loads(body)
                    if rec.get('provider') == 'anthropic':
                        stop = provider.get('stop_reason')
                        reason = 'length' if stop == 'max_tokens' else (stop or 'not disclosed')
                    else:
                        reason=provider['choices'][0].get('finish_reason') or 'not disclosed'
                except (ValueError, KeyError, TypeError, IndexError):
                    pass
            d['finish_reasons'][reason]+=1
            if not valid:
                d['invalid_finish_reasons'][reason]+=1
        effects={}
        for l,r in [('own5','matched5'),('own5','none'),('own20','matched20'),('own20','none')]:
            if l in arms:
                effects[f'{l}_minus_{r}']=conditional(by_case,l,r,summary['bootstrap_draws'],summary['bootstrap_seed'])
        result['models'][model]=dict(arms={a:dict(v) for a,v in arms.items()},paired_valid_sensitivity=effects)
    analysis.write_json(folder/'output_diagnostics.json',result)
    return result


def appendix(result):
    text=['','## Output completion and conditional comparisons','',result['interpretation'],'',
          '| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |',
          '|---|---|---:|---|---|']
    def label(reason_counts):
        return ', '.join(f'{x} {v}' for x,v in sorted(reason_counts.items())) or 'None'
    for model,d in result['models'].items():
        for arm,a in d['arms'].items():
            text.append(f"| {model} | {arm} | {a['valid']}/{a['n']} | {label(a['finish_reasons'])} | {label(a['invalid_finish_reasons'])} |")
    text.extend(['','| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |',
                 '|---|---|---:|---:|---:|---:|---:|---|'])
    for model,d in result['models'].items():
        for contrast,p in d['paired_valid_sensitivity'].items():
            effect='unavailable' if p['difference_pp'] is None else f"{p['difference_pp']:+.1f} pp"
            interval='unavailable' if not p['bootstrap_95_pp'] else ' to '.join(f'{x:+.1f}' for x in p['bootstrap_95_pp'])
            text.append(f"| {model} | {contrast} | {p['valid_exact_pairs']} | {p['sellers_with_valid_pairs']} | {p['correct_left']} | "
                        f"{p['correct_right']} | {effect} | {interval} |")
    return '\n'.join(text)+'\n'


def landing_page(summary, diag):
    focal=summary['primary_model']
    primary=summary['models'][focal]
    own=primary['arms']['own5']
    gain=primary['paired']['own5_minus_matched5']
    lo,hi=gain['bootstrap_95_pp']
    paragraphs=['# EbayBench seller readout','',
        f"On {summary['offers']:,} held-out offers from {summary['sellers']:,} sellers, {focal} matched "
        f"{own['correct']}/{own['total']} decisions ({own['accuracy_pct']:.1f}%) with five examples from the actual seller. "
        f"Its action accuracy changed by {gain['difference_pp']:+.1f} points compared with five examples from a similar seller "
        f"(95% seller-bootstrap interval {lo:+.1f} to {hi:+.1f}).",'',
        '## Strict accuracy and output completion','',
        'Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because '
        'it finishes a different number of valid answers or because its completed predictions differ.','',
        '| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |',
        '|---|---|---|---|---|']
    order=('own5','matched5','none')
    for model,m in summary['models'].items():
        d=diag['models'][model]
        a=d['arms']
        n=a['own5']['n']
        strict=' / '.join(str(m['arms'][k]['correct']) for k in order)
        valid=' / '.join(str(a[k]['valid']) for k in order)
        caps=' / '.join(str(a[k]['invalid_finish_reasons'].get('length',0)) for k in order)
        if all('not disclosed' in a[k]['finish_reasons'] and len(a[k]['finish_reasons'])==1 for k in order):
            caps='Not disclosed'
        v=d['paired_valid_sensitivity']['own5_minus_matched5']
        effect='unavailable' if v['difference_pp'] is None else f"{v['difference_pp']:+.1f} pp"
        paragraphs.append(f"| {model} | {strict} (each / {n}) | {valid} (each / {n}) | {caps} | {effect} (n={v['valid_exact_pairs']}) |")
    paragraphs.extend(['',diag['interpretation'],'','The reports list per-action recall, counter-price denominators, paired intervals, '
                       'two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. '
                       'Codex isolated sessions used low reasoning effort and did not expose a terminal reason.','',
                       '[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · '
                       '[Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)'])
    return '\n'.join(paragraphs)+'\n'
