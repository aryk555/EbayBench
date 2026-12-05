"""Paired, post-hoc 4,096 versus 1,024 output-token sensitivity on fixed first-offer prompts."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

import analysis
import grade_hosted
import hosted_diagnostics
from infer import packed
from output_budget import budget_plan

ARMS=('own5','matched5','none')


def budget_registration(base, study, model):
    conf=json.loads((base/'plan.json').read_text())
    analysis.require(all(conf.get(k)==v for k,v in budget_plan(model).items()) and conf['model']==model,
                     'Budget repeat registration does not match the fixed protocol.')
    analysis.require(conf['request_set_sha256']==analysis.digest(study/'stage20_requests.txt'),
                     'Budget repeat target IDs changed.')
    development=study/'development'
    arms=analysis.index(development/'assignments.jsonl','request')
    expected=[rid for arm in ('none','own5','matched5')
              for rid in sorted((rid for rid,r in arms.items() if r['condition']==arm),
                                key=lambda rid:sha256(('ebay-cap-dev/'+rid).encode()).digest())[:3]]
    analysis.require(conf['development_requests']==expected,'Budget repeat development sample changed.')
    selection=json.loads((base/'selection.json').read_text())
    analysis.require(selection.get('generation_cap')==4096,'Incorrect selected output cap.')
    return conf


def compare(folder, model):
    observed={}
    diag={}
    for cap in (1024,4096):
        path=folder/f'cap{cap}'
        with (path/'case_scores.csv').open() as source:
            rows=list(csv.DictReader(source))
        frame=defaultdict(dict)
        for row in rows:
            frame[row['case']][row['condition']]=row
        observed[cap]=frame
        s=json.loads((path/'results.json').read_text())
        diag[cap]=hosted_diagnostics.produce(path,s,{model:path/'locked_predictions'/(
            grade_hosted.PROVIDERS[model]+'.jsonl')})['models'][model]
    cases=sorted(observed[1024])
    analysis.require(cases==sorted(observed[4096]),'Cohort membership differs across caps.')
    keys=[observed[1024][case]['own5'] for case in cases]
    sampler=analysis.SellerBootstrap(keys,np.ones(len(cases)),s['bootstrap_draws'],s['bootstrap_seed'])
    full=np.ones(len(cases),dtype=bool)
    cap_delta={}
    out=dict(model=model,offers=len(cases),sellers=len({k['seller'] for k in keys}),
             scope='Same 60 offers. Output cap fixed after observing truncation in the original low-cap experiment.',
             conditions={},bootstrap_draws=s['bootstrap_draws'],bootstrap_seed=s['bootstrap_seed'])
    for arm in ARMS:
        both=defaultdict(dict)
        changed=Counter()
        strict={1024:[],4096:[]}
        valid={1024:[],4096:[]}
        errors={1024:[],4096:[]}
        for cid in cases:
            row={cap:observed[cap][cid][arm] for cap in (1024,4096)}
            a,b=row[1024],row[4096]
            analysis.require(all(a[k]==b[k] for k in ('request','seller','actual','actual_counter','ask','offer')),
                             'Repeated prompt or human action differs across caps.')
            for cap,r in row.items():
                strict[cap].append(int(r['correct']))
                valid[cap].append(int(r['predicted']!='invalid'))
                both[cid][str(cap)]=r
            if a['predicted']=='invalid' and b['predicted']!='invalid':
                changed['invalid_to_valid']+=1
                changed['new_valid_and_correct']+=int(b['correct'])
            if a['predicted']!='invalid' and b['predicted']=='invalid':
                changed['valid_to_invalid']+=1
                changed['lost_valid_and_correct']+=int(a['correct'])
            if 'invalid' not in (a['predicted'],b['predicted']):
                changed['correctness_gains_both_valid']+=int(b['correct'])>int(a['correct'])
                changed['correctness_losses_both_valid']+=int(b['correct'])<int(a['correct'])
            if a['actual']==a['predicted']==b['predicted']=='counter':
                for cap,r in row.items():
                    errors[cap].append(100*abs(float(r['predicted_counter'])-float(r['actual_counter']))/float(r['ask']))
        cap_delta[arm]=np.asarray(strict[4096])-np.asarray(strict[1024])
        delta_valid=np.asarray(valid[4096])-np.asarray(valid[1024])
        total_change=sum(cap_delta[arm])
        analysis.require(total_change==changed['new_valid_and_correct']-changed['lost_valid_and_correct']+
                         changed['correctness_gains_both_valid']-changed['correctness_losses_both_valid'],
                         'Output completion decomposition failed.')
        out['conditions'][arm]=dict(
            caps={str(cap):dict(correct=sum(strict[cap]),total=len(cases),**diag[cap]['arms'][arm]) for cap in (1024,4096)},
            strict_accuracy_delta=sampler.estimate(cap_delta[arm],full),
            valid_output_rate_delta=sampler.estimate(delta_valid,full),
            output_changes=dict(changed),
            gain_on_same_valid_offers=hosted_diagnostics.conditional(both,'4096','1024',s['bootstrap_draws'],s['bootstrap_seed']),
            counters_called_under_both_caps=dict(n=len(errors[1024]),median_abs_pct_ask={
                str(c):float(np.median(v)) if v else None for c,v in errors.items()}))
    out['change_in_own_minus_matched_gain_pp']=sampler.estimate(cap_delta['own5']-cap_delta['matched5'],full)
    out['change_in_own_minus_none_gain_pp']=sampler.estimate(cap_delta['own5']-cap_delta['none'],full)
    return out


def interval(d):
    lo,hi=d['bootstrap_95_pp']
    return f"{d['difference_pp']:+.1f} pp ({lo:+.1f} to {hi:+.1f})"


def report(d):
    n=d['offers']
    txt=[f"# {d['model']} output-budget sensitivity",'',
         f"Both token limits used the same {n} offers from {d['sellers']} sellers. The higher cap was fixed after "
         "observing truncation during the original 1,024-token run. All terminal invalid outputs count as wrong. "
         "The repeat used the same model, endpoint, price information, history and temperature.",'',
         '| History | Correct at 1,024 | Correct at 4,096 | Higher minus lower, 95% seller interval | Valid, low / high | Invalid length-capped, low / high |',
         '|---|---|---|---|---|---|']
    for arm in ARMS:
        a=d['conditions'][arm]
        l,h=a['caps']['1024'],a['caps']['4096']
        txt.append(f"| {arm} | {l['correct']}/{n} | {h['correct']}/{n} | {interval(a['strict_accuracy_delta'])} | "
                   f"{l['valid']} / {h['valid']} | {l['invalid_finish_reasons'].get('length',0)} / {h['invalid_finish_reasons'].get('length',0)} |")
    txt+=['',f"Raising the cap changed the real-minus-similar accuracy gain by **{interval(d['change_in_own_minus_matched_gain_pp'])}**. "
          f"The change in real-minus-no-history gain was {interval(d['change_in_own_minus_none_gain_pp'])}. "
          "Intervals resample complete sellers. A repeat generation can vary even at temperature zero.",'',
          '## How predictions changed','',
          '| History | Invalid to valid | Newly valid and correct | Valid to invalid | Lost valid and correct | Gain on pairs valid at both caps |',
          '|---|---|---|---|---|---|']
    for arm in ARMS:
        a=d['conditions'][arm];x=a['output_changes'];v=a['gain_on_same_valid_offers']
        gain=interval(v) if v['difference_pp'] is not None else 'unavailable'
        txt.append(f"| {arm} | {x.get('invalid_to_valid',0)} | {x.get('new_valid_and_correct',0)} | {x.get('valid_to_invalid',0)} | "
                   f"{x.get('lost_valid_and_correct',0)} | {gain} (n={v['valid_exact_pairs']}) |")
    txt+=['','The valid-pair analysis selects on both outputs and is descriptive. A change in strict accuracy can come from '
          'more valid answers or different choices when both runs gave valid answers. The JSON includes the exact decomposition, '
          'paired counter-price comparisons and every observed finish reason.','',
          '[1,024-token readout](cap1024/report.md) · [4,096-token readout](cap4096/report.md) · '
          '[Paired diagnostics](budget_comparison.json) · [Source proofs](source_proof.json)']
    return '\n'.join(txt)+'\n'


def grade(provider, check=False, root=grade_hosted.ROOT):
    study=root/'runs/deadline'
    planfile=study/('six_stage20_plan.json' if provider in grade_hosted.hosted.EXTRA_MODELS
                    else 'stage20_four_models_scoring_plan.json')
    original=json.loads(planfile.read_text())
    model=next(m for m in original['models'] if grade_hosted.PROVIDERS[m]==provider)
    plan=dict(original,models=[model],primary_model=model)
    assignments,ids=grade_hosted.selected_ids(study,plan)
    base=root/'runs/sensitivity'/provider
    low=grade_hosted.sources(root,'deadline',model,'stage20')
    high=sorted(base.glob('test-*/predictions.jsonl'))
    sets={1024:low,4096:high}
    counts={str(cap):grade_hosted.counts_only({model:files},assignments,ids)[model] for cap,files in sets.items()}
    complete=all(n==len(ids) for n in counts.values())
    status=dict(cohort='stage20_output_budget',provider=provider,model=model,requests_per_cap=len(ids),
                received=counts,state='ready' if complete else 'awaiting_predictions')
    if not complete or check:
        print(packed(status));return complete
    config=budget_registration(base,study,model)
    final=base/'stage20_results'
    sealed=None
    if final.exists():
        sealed=json.loads((final/'source_proof.json').read_text())
        for f,d in sealed['outputs_sha256'].items():
            analysis.require(analysis.digest(final/f)==d,'Published budget comparison changed.')
    with TemporaryDirectory(dir=base) as td:
        temp=Path(td)
        dest=temp/'publication';dest.mkdir()
        projected=dest/'scoring_plan.json'
        analysis.write_json(projected,plan)
        proofs={}
        specs={}
        for cap,files in sets.items():
            tmp=temp/f'raw{cap}';tmp.mkdir()
            source,spec=grade_hosted.seal(root,study,plan,'stage20',{model:files},ids,tmp,cap)
            proofs[str(cap)]=source[model]
            analysis.require(all(v['endpoint']==config['endpoint'] for v in source[model]['sources']),
                             'Serving endpoint differs across caps or from registration.')
            specs[cap]=spec
        if sealed:
            analysis.require(proofs==sealed['caps'] and
                             analysis.digest(base/'plan.json')==sealed['registration_sha256'] and
                             analysis.digest(projected)==sealed['scoring_plan_sha256'],
                             'Original receipts or frozen plans changed since budget readout.')
            status.update(state='already_published',output=str(final.relative_to(root)));print(packed(status));return True
        for cap in sets:
            p=dest/f'cap{cap}'
            analysis.score(SimpleNamespace(frame=study/'frame',plan=projected,log=specs[cap],output_dir=p))
            (temp/f'raw{cap}'/'locked_predictions').rename(p/'locked_predictions')
        comp=compare(dest,model)
        analysis.write_json(dest/'budget_comparison.json',comp)
        (dest/'README.md').write_text(report(comp))
        checks={p.relative_to(dest).as_posix():analysis.digest(p) for p in sorted(dest.rglob('*')) if p.is_file()}
        analysis.write_json(dest/'source_proof.json',dict(caps=proofs,outputs_sha256=checks,
                            registration_sha256=analysis.digest(base/'plan.json'),scoring_plan_sha256=analysis.digest(projected)))
        dest.rename(final)
    status.update(state='published',output=str(final.relative_to(root)));print(packed(status));return True


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('provider',choices=['deepseek','qwen',*grade_hosted.hosted.EXTRA_MODELS])
    cli.add_argument('--check',action='store_true')
    opts=cli.parse_args();grade(opts.provider,opts.check)
