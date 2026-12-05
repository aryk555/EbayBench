"""Grade a frozen common cohort only when every named model has a terminal response."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from urllib.parse import urlsplit

import analysis
import hosted
from infer import answer, body, packed, sha

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    'stage20': ('deadline', 'stage20_four_models_scoring_plan.json', 'stage20_four_models_results'),
    'deadline': ('deadline', 'four_models_scoring_plan.json', 'four_models_results'),
    'expanded': ('expanded', 'open_models_scoring_plan.json', 'open_models_results'),
}
PROVIDERS = {
    'deepseek-ai/DeepSeek-V4.1-Flash-1017': 'deepseek',
    'Qwen/Qwen3.8-2.4T-A95B': 'qwen',
    'gpt-6.2-astra': 'astra',
    'gpt-5.6-luna': 'luna',
    **{model: provider for provider, (model, _) in hosted.EXTRA_MODELS.items()},
}
EXTENDED_PANELS = {
    'stage20': ('six_stage20_plan.json', 'six_stage20_results'),
    'deadline': ('six_deadline_plan.json', 'six_deadline_results'),
    'expanded': ('four_open_expanded_plan.json', 'four_open_expanded_results'),
}
DIRECT_PANELS = {
    'stage20': ('direct_five_stage20_plan.json','five_direct_stage20_results'),
    'deadline': ('direct_five_deadline_plan.json','five_direct_deadline_results'),
    'expanded': ('direct_three_expanded_plan.json','three_direct_expanded_results'),
}


def sources(root, family, model, stage, repair_profile=None, repair_root=None):
    provider = PROVIDERS[model]
    if provider in ('astra', 'luna'):
        path = root / 'runs' / family / 'models' / model / 'predictions.jsonl'
        return [path] if path.exists() else []
    base = ((repair_root or root / 'runs/format-repair') / 'test' / repair_profile / provider / family
            if repair_profile else root / 'runs/hosted' / provider / family)
    names = {'stage20': ['stage20-*'], 'deadline': ['stage20-*', 'extension95-*'],
             'expanded': ['expanded-*']}[stage]
    return sorted(p for name in names for p in base.glob(name + '/predictions.jsonl'))


def selected_ids(study, plan):
    frame = study / 'frame'
    assignment_file = frame / 'assignments.jsonl'
    analysis.require(analysis.digest(assignment_file) == plan['frame_sha256']['assignments.jsonl'],
                     'Frozen assignment file changed.')
    cases = set(plan['case_ids'])
    all_requests = analysis.index(assignment_file, 'request')
    selected = {rid for rid, row in all_requests.items() if row['case'] in cases}
    analysis.require(len(selected) == plan['requests_per_model'], 'Invalid frozen request set.')
    return all_requests, selected


def counts_only(files, assignments, selected):
    counts = {}
    for model, paths in files.items():
        seen = set()
        for path in paths:
            for row in analysis.lines(path):
                rid = row['request']
                analysis.require(rid in assignments and row.get('model') == model,
                                 f'Unexpected model or request in {path}.')
                if rid in selected:
                    analysis.require(rid not in seen, f'Duplicate receipt for {model}/{rid}.')
                    analysis.require(row.get('prompt_sha256') == assignments[rid]['prompt_sha256'],
                                     f'Prompt hash mismatch for {model}/{rid}.')
                    analysis.require(row.get('kind') in ('valid', 'invalid'),
                                     f'Expected a terminal receipt for {model}/{rid}.')
                    seen.add(rid)
        counts[model] = len(seen)
    return counts


def verify_source(model, path, batches, cap, output_mode=None):
    provider = PROVIDERS[model]
    if provider in ('astra', 'luna'):
        return {'interface': 'Codex isolated respondent', 'reasoning_effort': 'low'}
    folder = path.parent
    settings_file = folder / 'settings.json'
    settings = json.loads(settings_file.read_text())
    endpoint = settings['endpoint']
    u = urlsplit(endpoint)
    analysis.require(u.scheme == 'https' and u.hostname and not u.username and not u.password and
                     not u.query and u.path.endswith('/chat/completions'), 'Invalid hosted endpoint.')
    if provider == 'deepseek':
        analysis.require(endpoint == hosted.DEEPSEEK[1], 'Unregistered DeepSeek endpoint.')
    if provider in hosted.EXTRA_MODELS:
        analysis.require((model, endpoint) == hosted.EXTRA_MODELS[provider], 'Model deployment changed.')
    analysis.require(folder.name in batches, 'Unregistered inference shard.')
    batch = batches[folder.name]
    analysis.require(hosted.recorded(folder, batch, model, endpoint, cap, output_mode) == len(batch),
                     f'Incomplete or relocated shard {folder.name}.')
    return {'interface': 'Modal chat completions', 'endpoint': endpoint,
            'settings_sha256': analysis.digest(settings_file)}


def check_http_receipt(rec, settings, prompt):
    analysis.require(rec.get('sent_body_sha256')==sha(packed(body(settings,prompt))),
                     'Sent HTTP payload disagrees with the frozen settings or prompt.')
    response, raw, valid = {}, None, False
    try:
        response=json.loads(rec['provider_body'])
        raw=answer(response,settings['api'])
        analysis.validate(raw)
        valid=True
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):
        pass
    echoed=response.get('model') if isinstance(response,dict) else None
    analysis.require(echoed==rec.get('returned_model') and raw==rec.get('raw') and
                     rec.get('kind')==('valid' if valid else 'invalid'),
                     'Projected reply, validity or model ID disagrees with the original provider envelope.')


def seal(root, study, plan, stage, files, selected, output, cap=1024, output_mode=None):
    """Snapshot only the selected raw replies and verify the recorded inference provenance."""
    family, _, batch_list = hosted.get_lanes(stage)
    batches = dict(batch_list)
    if cap==4096:
        analysis.require(stage=='stage20','Unexpected sensitivity cohort.')
        batches={f'test-{i}':batch for i,(_,batch) in enumerate(batch_list)}
    sessions = {}
    if family == 'deadline':
        sessions = analysis.index(study / 'isolated_schedule.jsonl', 'request')
    sources_manifest, specs = {}, []
    merged = output / 'locked_predictions'
    merged.mkdir()
    for model in plan['models']:
        provider = PROVIDERS[model]
        target = merged / (provider + '.jsonl')
        echoes = Counter()
        model_sources = []
        endpoints = set()
        seen = set()
        with target.open('xb') as dest:
            for path in files[model]:
                proof = verify_source(model, path, batches, cap, output_mode)
                if 'endpoint' in proof:
                    endpoints.add(proof['endpoint'])
                    settings=json.loads((path.parent/'settings.json').read_text())
                    prompts={r['request']:analysis.prompt(r) for r in batches[path.parent.name]}
                log_hash = sha256()
                used = 0
                with path.open('rb') as raw:
                    for line in raw:
                        if not line.strip():
                            continue
                        rec = json.loads(line)
                        rid = rec['request']
                        if rid not in selected:
                            continue
                        analysis.require(rid not in seen, 'Duplicate terminal receipt in snapshot.')
                        seen.add(rid)
                        if provider in ('astra', 'luna'):
                            analysis.require(rec.get('session') == sessions[rid]['session'] and
                                             rec.get('interface') == 'Codex isolated respondent' and
                                             rec.get('reasoning_effort') == 'low' and
                                             isinstance(rec.get('raw'), str) and rec['raw'].strip(),
                                             f'Unverifiable isolated response: {model}/{rid}.')
                        else:
                            analysis.require(isinstance(rec.get('http'), int) and 200 <= rec['http'] < 300,
                                             f'No terminal HTTP response for {model}/{rid}.')
                            check_http_receipt(rec,settings,prompts[rid])
                            returned = rec.get('returned_model')
                            if returned:
                                analysis.require(returned in (model, model.rsplit('/',1)[-1]),
                                                 f'Provider returned unexpected model {returned!r} for {model}.')
                            echoes[returned or '(not echoed)'] += 1
                        dest.write(line)
                        log_hash.update(line)
                        used += 1
                model_sources.append(dict(path=path.relative_to(root).as_posix(), selected_rows=used,
                                          selected_bytes_sha256=log_hash.hexdigest(), **proof))
        analysis.require(seen == selected and len(endpoints)<=1, f'Changed coverage or endpoint: {model}.')
        sources_manifest[model] = {'sources': model_sources, 'model_ids_echoed': dict(echoes),
                                   'snapshot_sha256': analysis.digest(target)}
        specs.append(f'{model}={target}')
    return sources_manifest, specs


def grade(stage, check=False, root=ROOT, provider=None, extended=False, repair=False, direct=False, modal_only=False, standalone_glm=False):
    family, planname, resultname = STAGES[stage]
    if standalone_glm:
        provider, repair = 'glm', True
    if extended or repair:
        planname, resultname = EXTENDED_PANELS[stage]
    if direct:
        repair=True
        planname,resultname=DIRECT_PANELS[stage]
    study = root / 'runs' / family
    planfile, final = study / planname, study / resultname
    plan = json.loads(planfile.read_text())
    if modal_only:
        ids=[m for m in plan['models'] if PROVIDERS[m] not in ('astra','luna')]
        plan=dict(plan,models=ids,primary_model=ids[0])
        final=study/('modal_only_'+stage+'_results')
    if provider:
        ids=[m for m in plan['models'] if PROVIDERS[m]==provider]
        analysis.require(len(ids)==1 and provider in ('deepseek','qwen',*hosted.EXTRA_MODELS),
                         'Unsupported projected model.')
        plan=dict(plan,models=ids,primary_model=ids[0])
        final=study/(provider+'_'+stage+'_results')
    repair_profile, mode, cap = None, None, 1024
    repair_root = root / 'runs/format-repair'
    if repair:
        import format_lane
        if standalone_glm:
            import standalone_glm as glm
            repair_root = repair_root / 'standalone-glm'
            repair_profile = glm.selected()
            options = glm.OPTIONS
        else:
            repair_profile = format_lane.selected('direct3' if direct else 'all')
            options = format_lane.OPTIONS
        if not repair_profile:
            print(packed(dict(cohort=stage, state='awaiting_common_format_qualification')))
            return False
        mode, cap = options[repair_profile]
        final = repair_root / 'results' / repair_profile / final.name
        if not check:
            final.parent.mkdir(parents=True, exist_ok=True)
    assignments, expected = selected_ids(study, plan)
    files = {model: sources(root, family, model, stage, repair_profile, repair_root) for model in plan['models']}
    totals = counts_only(files, assignments, expected)
    opened = all(n == len(expected) for n in totals.values())
    status = dict(cohort=stage, requests_per_model=len(expected), received=totals,
                  state='ready' if opened else 'awaiting_predictions')
    if not opened or check:
        print(packed(status))
        return opened
    qualification = ({'glm_qualification_sha256': analysis.digest(repair_root/'qualification.json'),
                      'glm_addendum_sha256': analysis.digest(repair_root/'plan.json')} if standalone_glm else {})
    if final.exists():
        proof=json.loads((final/'source_proof.json').read_text())
        analysis.require(analysis.digest(planfile)==proof['scoring_plan_sha256'], 'Scoring plan changed after publication.')
        analysis.require(all(proof.get(k) == v for k,v in qualification.items()), 'GLM qualification changed.')
        for f,d in proof['outputs_sha256'].items():
            analysis.require(analysis.digest(final/f)==d, f'Published file changed: {f}.')
        # A later invocation replays the source receipts, including native HTTP
        # envelope extraction, before confirming an existing publication.
        with TemporaryDirectory() as folder:
            source_proof,_=seal(root,study,plan,stage,files,expected,Path(folder),cap,mode)
        analysis.require(source_proof==proof['models'],'Published source snapshots or model settings changed.')
        status.update(state='already_published', output=str(final.relative_to(root)))
        print(packed(status))
        return True

    from hosted_brief import publish
    from hosted_diagnostics import produce, appendix, landing_page
    with TemporaryDirectory(dir=study) as folder:
        temp = Path(folder)
        proof, logs = seal(root, study, plan, stage, files, expected, temp, cap, mode)
        scored = temp / 'scored'
        score_plan=planfile
        if provider or modal_only:
            score_plan=temp/'scoring_plan.json'
            analysis.write_json(score_plan,plan)
        analysis.score(SimpleNamespace(frame=study/'frame', plan=score_plan, log=logs, output_dir=scored))
        if provider or modal_only:
            score_plan.rename(scored/'scoring_plan.json')
        (temp / 'locked_predictions').rename(scored / 'locked_predictions')
        files={model: scored / 'locked_predictions' / (PROVIDERS[model]+'.jsonl') for model in plan['models']}
        diagnostics=produce(scored, json.loads((scored/'results.json').read_text()), files)
        with (scored/'report.md').open('a') as report:
            report.write(appendix(diagnostics))
        landing=landing_page(json.loads((scored/'results.json').read_text()),diagnostics)
        explanation=None
        if repair:
            explanation=(f"Development-qualified Modal setting: {repair_profile}, {cap:,} total output tokens, "
                         "enforced JSON schema. Any included Codex results reuse the original isolated calls.")
            landing=explanation+"\n\n"+landing.replace('a 1,024-token generation cap',f'a {cap:,}-token generation cap')
            with (scored/'report.md').open('a') as report:
                report.write("\n## Corrected serving configuration\n\n"+explanation+"\n")
        (scored/'README.md').write_text(landing)
        publish(scored, stage, diagnostics, configuration=explanation)
        if standalone_glm:
            # The sealed source shards retain every raw response. A single concatenation of
            # 9,204 reasoning replies can exceed the maximum file size in a Git publication.
            (scored / 'locked_predictions/glm.jsonl').unlink()
            (scored / 'locked_predictions').rmdir()
        checks = {p.relative_to(scored).as_posix(): analysis.digest(p) for p in sorted(scored.rglob('*')) if p.is_file()}
        analysis.write_json(scored/'source_proof.json', dict(scoring_plan_sha256=analysis.digest(planfile),
                                                            cohort=stage, models=proof, outputs_sha256=checks, **qualification))
        scored.rename(final)
    status.update(state='published', output=str(final.relative_to(root)))
    print(packed(status))
    return True


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage', choices=[*STAGES, 'all'])
    ap.add_argument('--provider',choices=('deepseek','qwen',*hosted.EXTRA_MODELS),help='Grade one open model on the identical frozen cohort.')
    ap.add_argument('--extended',action='store_true',help='Use the separately frozen panel including Kimi and GLM.')
    ap.add_argument('--repair',action='store_true',help='Grade the separate development-qualified responses.')
    ap.add_argument('--direct',action='store_true',help='Grade the three models that passed direct-answer development.')
    ap.add_argument('--modal-only',action='store_true',help='Only include the eligible Modal models from the chosen panel.')
    ap.add_argument('--check',action='store_true', help='Only count receipt IDs and verify prompt hashes. Never grade.')
    ap.add_argument('--require-complete',action='store_true',help='Exit 3 if any requested cohort is outstanding.')
    args=ap.parse_args()
    stages=list(STAGES) if args.stage=='all' else [args.stage]
    outcomes=[grade(stage,args.check,provider=args.provider,extended=args.extended,repair=args.repair,
                    direct=args.direct,modal_only=args.modal_only) for stage in stages]
    if args.require_complete and not all(outcomes):
        raise SystemExit(3)
