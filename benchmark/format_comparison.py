"""On exactly the same offers, measure how much returning a final decision changes scores."""
import csv
import json
from pathlib import Path
import numpy as np

from analysis import SellerBootstrap, digest, write_json
import format_lane
import hosted
from grade_hosted import DIRECT_PANELS, EXTENDED_PANELS, PROVIDERS, STAGES


def records(folder, model):
    proof=json.loads((folder/'source_proof.json').read_text())
    raw=folder/'case_scores.csv'
    if digest(raw)!=proof['outputs_sha256'][raw.name]:
        raise ValueError("Case-score checksum changed.")
    with raw.open() as f:
        rows=[r for r in csv.DictReader(f) if r['model']==model and r['condition'] in format_lane.ARMS]
    pairs={(r['case'],r['condition']):r for r in rows}
    if len(pairs)!=len(rows):
        raise ValueError('Duplicate case and history condition.')
    return pairs


def compare(old, new, model):
    left,right=records(old,model),records(new,model)
    if not left or left.keys()!=right.keys():
        raise ValueError('Case or condition set differs between serving configurations.')
    for key in left:
        for name in ('seller','stratum','request','actual','actual_counter','offer','ask'):
            if left[key][name]!=right[key][name]: raise ValueError('Frozen case differs: '+name)
    cases=sorted(case for case,arm in left if arm=='own5')
    keys=[left[c,'own5'] for c in cases]
    sampler=SellerBootstrap(keys,np.ones(len(cases)),20000,24306)
    all_cases=np.ones(len(cases),dtype=bool)
    results={}; delta={}
    for arm in format_lane.ARMS:
        old_rows=[left[c,arm] for c in cases]; new_rows=[right[c,arm] for c in cases]
        hit=lambda row: int(row['correct'].lower() in ('1','true'))
        before=np.array([hit(r) for r in old_rows]); after=np.array([hit(r) for r in new_rows])
        valid_before=np.array([r['predicted']!='invalid' for r in old_rows])
        valid_after=np.array([r['predicted']!='invalid' for r in new_rows])
        delta[arm]=after-before
        results[arm]=dict(offers=len(cases),original_correct=int(before.sum()),corrected_correct=int(after.sum()),
            original_valid=int(valid_before.sum()),corrected_valid=int(valid_after.sum()),
            original_invalid_now_correct=int(np.sum(~valid_before & (after==1))),
            original_correct_now_invalid=int(np.sum((before==1) & ~valid_after)),
            common_valid=int(np.sum(valid_before & valid_after)),
            delta=sampler.estimate(delta[arm],all_cases))
    return dict(model=model,sellers=len({k['seller'] for k in keys}),arms=results,
        change_in_seller_specific_gain=sampler.estimate(delta['own5']-delta['matched5'],all_cases))


def read_summary(folder, profile=None, repair_root=Path('runs/format-repair')):
    """Check the published summary and the serving route recorded for each model."""
    proof = json.loads((folder / 'source_proof.json').read_text())
    summary = folder / 'results.json'
    if digest(summary) != proof['outputs_sha256'][summary.name]:
        raise ValueError(f'Unverified summary in {folder}.')
    data = json.loads(summary.read_text())
    if set(data['models']) != set(proof['models']):
        raise ValueError(f'Model roster disagrees with source proof in {folder}.')
    family = STAGES[proof['cohort']][0]
    for model, details in proof['models'].items():
        provider = PROVIDERS[model]
        if provider in ('astra', 'luna'):
            base = Path('runs', family, 'models', model)
        elif profile:
            base = repair_root / 'test' / profile / provider / family
        else:
            base = Path('runs/hosted', provider, family)
        if not details['sources'] or not all(Path(s['path']).is_relative_to(base) for s in details['sources']):
            raise ValueError(f'Unexpected serving route for {model} in {folder}.')
    return data, proof


def find_report(base, candidates, model, profile=None):
    for name in candidates:
        folder = base / name
        if (folder / 'source_proof.json').is_file():
            data, _ = read_summary(folder, profile)
            if model in data['models']:
                return folder
    return None


def publish(profile, providers):
    corrected = hosted.RUNS / 'format-repair/results' / profile
    output = hosted.RUNS / 'format-repair/comparison' / profile
    rows = []
    all_results = {}
    models = {v: k for k, v in PROVIDERS.items()}
    for cohort, (family, _, original_panel) in STAGES.items():
        direct_panel = DIRECT_PANELS[cohort][1]
        full_panel = EXTENDED_PANELS[cohort][1]
        for provider in providers:
            model = models[provider]
            single = f'{provider}_{cohort}_results'
            new = find_report(corrected, (single, direct_panel, full_panel, f'modal_only_{cohort}_results'), model, profile)
            if new is None:
                continue
            old = find_report(hosted.RUNS / family, (single, full_panel, original_panel), model)
            if old is None:
                continue
            result = compare(old, new, model)
            result['profile'] = profile
            result['source_proofs'] = {name: str((folder / 'source_proof.json').relative_to(hosted.RUNS))
                                        for name, folder in [('original', old), ('corrected', new)]}
            all_results[cohort+'/'+provider] = result
            for arm,s in result['arms'].items():
                e=s['delta']; lo,hi=e['bootstrap_95_pp']; n=s['offers']
                rows.append(f"| {n:,} | {model} | {arm} | {s['original_valid']}/{n} → {s['corrected_valid']}/{n} | "
                            f"{s['original_correct']}/{n} → {s['corrected_correct']}/{n} | "
                            f"{e['difference_pp']:+.1f} ({lo:+.1f} to {hi:+.1f}) |")
    if not rows:return
    output.mkdir(parents=True,exist_ok=True)
    write_json(output/'results.json',all_results)
    _, cap = format_lane.OPTIONS[profile]
    (output/'README.md').write_text('\n'.join([f'# Original versus {profile} responses','',
        f'The original 1,024-token run and the corrected {cap:,}-token {profile} run used the same offers and '
        'historical examples. The correction enforces a response schema and increases the output allowance. '
        + ('This configuration also requests disabled thinking. ' if profile == 'direct' else
           'This configuration retains the provider’s default reasoning. ') +
        'The separate 4,096-token experiment estimates the effect of changing only the allowance. '
        'The 60 offers are nested inside the 345. The 2,934-offer cohort is independent.', '',
        '| Offers | Model | History | Valid, before → after | Correct, before → after | Change, pp (95% seller interval) |',
        '|---:|---|---|---:|---:|---:|',*rows,'',
        'The JSON includes the change in the real-minus-similar advantage and the number of previously invalid '
        'answers that became correct. Invalid first responses count as incorrect in both configurations.','']))


def main():
    profiles = {}
    for panel, providers in [('direct3', format_lane.DIRECT_MODELS), ('all', format_lane.MODELS)]:
        profile = format_lane.selected(panel)
        if profile:
            profiles[profile] = providers
    for profile, providers in profiles.items():
        publish(profile, providers)


if __name__=='__main__':
    main()
