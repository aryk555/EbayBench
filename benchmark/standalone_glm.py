"""Separately qualify and run GLM on the registered offer and history-length rosters."""
import argparse
from collections import Counter
import json

import format_lane
import grade_hosted
import history_curve
import hosted
from infer import body, packed, sha
from predict import prompt

BASE = format_lane.BASE / 'standalone-glm'
OPTIONS = {'reasoning16384': ('schema', 16384), 'direct32768': ('schema-direct', 32768)}
MODEL, ENDPOINT = hosted.EXTRA_MODELS['glm']
ORIGINAL_DEV = format_lane.BASE / 'dev/reasoning/glm'
LONG_DEV = BASE / 'dev/direct32768/glm'


def design():
    cards, assignments = format_lane.sample_dev()
    return dict(
        version=1, provider='glm', model=MODEL, endpoint=ENDPOINT,
        evaluation='Separate GLM deployment study, scored within configuration.',
        development=dict(requests=90, required_valid=89, required_per_arm=29, temperature=0,
            roster_sha256=sha(packed([(r['request'], assignments[r['request']], sha(prompt(r))) for r in cards])),
            selection_order=list(OPTIONS), settings={name:list(config) for name,config in OPTIONS.items()},
            rule='First replay the prior schema/16384 GLM calls. Only on failure, make fresh schema-direct/32768 calls on the identical 90 requests. Both direct thinking flags are false. No target labels inform selection. Stop if neither passes.'),
        cohort_plans={stage:hosted.digest(hosted.RUNS/grade_hosted.STAGES[stage][0]/plans[0])
                      for stage,plans in grade_hosted.EXTENDED_PANELS.items()},
        cohort_offers=[60,345,2934], cohort_requests=[180,1035,9204],
        history_length_plan_sha256=hosted.digest(history_curve.BASE/'plan.json'),
        length_addendum=dict(model=MODEL, lengths=[5,10,15,20], histories=['own','matched'],
            checkpoints=[[10,30,240],[67,201,1608]], fresh_calls=True,
            contrasts='Reuse the registered seller-clustered score for the same offers and nested histories. '
                      'Compare GLM only within its independently selected setting.'),
        progression='Score 60 offers and the 30-offer length checkpoint before extending either to the larger rosters.'
    )


def check_plan():
    if json.loads((BASE/'plan.json').read_text()) != design():
        raise ValueError('Inputs or settings differ from the published standalone GLM addendum.')


def replay(folder, profile, cards, assignments):
    mode, cap = OPTIONS[profile]
    count = hosted.recorded(folder, cards, MODEL, ENDPOINT, cap, mode)
    if count != len(cards):
        raise ValueError(f'Incomplete development evidence for {profile}: {count}/{len(cards)}')
    settings = json.loads((folder/'settings.json').read_text())
    prompts = {r['request']:prompt(r) for r in cards}
    valid = Counter()
    reasoning = length_stops = tokens = 0
    for row in hosted.rows(folder/'predictions.jsonl'):
        if not isinstance(row.get('http'), int) or not 200 <= row['http'] < 300:
            raise ValueError('Missing terminal GLM development response.')
        if row.get('returned_model') not in (None, MODEL, MODEL.rsplit('/',1)[-1]):
            raise ValueError('GLM development model ID changed.')
        grade_hosted.check_http_receipt(row, settings, prompts[row['request']])
        if row['kind'] == 'valid':
            valid[assignments[row['request']]] += 1
        # Some terminal but invalid HTTP responses contain no usable JSON envelope.
        try:
            env = json.loads(row['provider_body'])
            choice = (env.get('choices') or [{}])[0]
            msg = choice.get('message') or {}
            reasoning += bool(msg.get('reasoning_content') or msg.get('reasoning'))
            length_stops += choice.get('finish_reason') == 'length'
            tokens += (env.get('usage') or {}).get('completion_tokens',0)
        except (ValueError, TypeError, AttributeError, IndexError):
            pass
    passed = sum(valid.values()) >= 89 and all(valid[arm] >= 29 for arm in format_lane.ARMS)
    return dict(profile=profile, passed=passed, received=count,
                valid_per_arm={arm:valid[arm] for arm in format_lane.ARMS},
                server_returned_reasoning=reasoning, length_stops=length_stops, output_tokens=tokens,
                receipts=str(folder.relative_to(hosted.ROOT)), receipts_sha256=hosted.digest(folder/'predictions.jsonl'),
                settings_sha256=hosted.digest(folder/'settings.json'))


def rejected_probe(cards):
    """Record a documented 400/422 for this exact schema probe. Transport errors remain retryable."""
    attempts = LONG_DEV/'attempts.jsonl'
    if not attempts.is_file():
        return None
    config = json.loads((LONG_DEV/'settings.json').read_text())
    if hosted.recorded(LONG_DEV,cards,MODEL,ENDPOINT,32768,'schema-direct') != 0:
        return None
    first = cards[0]
    for event in hosted.rows(attempts):
        detail = event['detail']
        if (event['event'] == 'http_error' and detail.get('http') in (400,422)
                and event['request'] == first['request']
                and detail.get('sent_body_sha256') == sha(packed(body(config,prompt(first))))):
            return dict(profile='direct32768', passed=False, received=0, probe_http=detail['http'],
                        attempts_sha256=hosted.digest(attempts), settings_sha256=hosted.digest(LONG_DEV/'settings.json'),
                        receipts=str(LONG_DEV.relative_to(hosted.ROOT)))
    return None


def selection(run_dev=False):
    check_plan()
    cards, assignments = format_lane.sample_dev()
    first = replay(ORIGINAL_DEV, 'reasoning16384', cards, assignments)
    measurements = [first]
    if not first['passed']:
        config = OPTIONS['direct32768']
        n = hosted.recorded(LONG_DEV, cards, MODEL, ENDPOINT, config[1], config[0])
        rejection = rejected_probe(cards) if not n else None
        if n < len(cards) and run_dev and not rejection:
            # Probe one request before launching the other 89. Reruns rehydrate first replies.
            code = 0
            if not n:
                code = format_lane.evaluate('glm','direct32768',cards,LONG_DEV,limit=1,config=config,timeout=900)
            if not code:
                code = format_lane.evaluate('glm','direct32768',cards,LONG_DEV,jobs=4,config=config,timeout=900)
            if code:
                rejection = rejected_probe(cards)
                if not rejection:
                    raise RuntimeError('GLM development collection stopped. Inspect the retained HTTP attempts.')
        measurements.append(rejection or replay(LONG_DEV, 'direct32768', cards, assignments))
    return dict(plan_sha256=hosted.digest(BASE/'plan.json'), model=MODEL,
                profile=next((r['profile'] for r in measurements if r['passed']), None),
                development=measurements)


def qualify():
    record = selection(run_dev=True)
    path = BASE/'qualification.json'
    if path.exists() and json.loads(path.read_text()) != record:
        raise ValueError('Previously published GLM qualification differs from replay.')
    hosted.save(path, record)
    print(packed(record))


def selected():
    record = selection()
    if json.loads((BASE/'qualification.json').read_text()) != record:
        raise ValueError('Standalone GLM qualification does not match the replayed evidence.')
    return record['profile']


def batches(lane):
    if lane.startswith('length'):
        roster = history_curve.design()
        if json.loads((history_curve.BASE/'plan.json').read_text()) != history_curve.plan(roster):
            raise ValueError('History assignments disagree with the original frozen roster.')
        groups = [(f'batch-{i:02d}',[c for c,_ in batch]) for i,batch in enumerate(roster)]
        return ('history-length/predictions', '', groups[:2] if lane == 'length30' else groups[2:])
    family, _, groups = hosted.get_lanes(lane)
    if lane == 'deadline':
        groups = [(n,cs) for n,cs in groups if n.startswith('extension95-')]
    return 'test', family, groups


def collect(lane, jobs, part, parts, checkpoint=None):
    profile = selected()
    if not profile:
        raise ValueError('GLM did not qualify.')
    if lane not in ('stage20','length30'):
        if not (BASE/'results'/profile/'glm_stage20_results/source_proof.json').is_file() or not (
                BASE/'history-length/results'/profile/'glm/10-sellers/results.json').is_file():
            raise ValueError('Both registered small checkpoints must be scored before expansion.')
    section, family, groups = batches(lane)
    for name, cards in groups[part::parts]:
        output = BASE/section/profile/'glm'/family/name
        mode, cap = OPTIONS[profile]
        count = hosted.recorded(output,cards,MODEL,ENDPOINT,cap,mode)
        if count == len(cards):
            continue
        try:
            if format_lane.evaluate('glm',profile,cards,output,jobs,config=(mode,cap),timeout=900):
                raise RuntimeError(f'Incomplete GLM shard {name}.')
            if hosted.recorded(output,cards,MODEL,ENDPOINT,cap,mode) != len(cards):
                raise ValueError(f'Incomplete GLM shard {name}.')
        finally:
            if checkpoint and output.is_dir():
                checkpoint(output)


def score(lane):
    profile = selected()
    if not profile:
        raise ValueError('GLM did not qualify.')
    if lane.startswith('length'):
        roster = history_curve.design()
        if json.loads((history_curve.BASE/'plan.json').read_text()) != history_curve.plan(roster):
            raise ValueError('History assignments disagree with the registered plan.')
        complete = history_curve.score('glm',roster,lane=='length201',base=BASE/'history-length',
                                       profile=profile,config=OPTIONS[profile])
    else:
        complete = grade_hosted.grade(lane, standalone_glm=True)
    if not complete:
        raise ValueError(f'Incomplete standalone GLM checkpoint: {lane}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=['freeze','qualify','selected','collect','score'])
    parser.add_argument('--lane',choices=['stage20','deadline','expanded','length30','length201'])
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--part',type=int,default=0)
    parser.add_argument('--parts',type=int,default=1)
    parser.add_argument('--publish-shards', action='store_true')
    args = parser.parse_args()
    if args.task == 'freeze':
        if (BASE/'plan.json').exists():
            check_plan()
        else:
            hosted.save(BASE/'plan.json', design())
    elif args.task == 'qualify':
        qualify()
    elif args.task == 'selected':
        print(selected() or 'unqualified')
    elif not args.lane or not 0 <= args.part < args.parts or args.jobs < 1:
        parser.error('Expected a lane, valid shard partition and a positive job count.')
    elif args.task == 'score':
        score(args.lane)
    else:
        import subprocess
        def publish(folder):
            subprocess.run(['bash','benchmark/publish_format.sh',str(folder.relative_to(format_lane.BASE))],
                           check=True,cwd=hosted.ROOT)
        collect(args.lane,args.jobs,args.part,args.parts,publish if args.publish_shards else None)


if __name__ == '__main__':
    main()
