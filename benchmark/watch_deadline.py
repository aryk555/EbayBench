"""Collect two isolated models and score each frozen, fully observed seller cohort."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace

import analysis

REPO = Path(__file__).resolve().parents[1]
BENCH = REPO / 'benchmark'
MODELS = ('gpt-6.2-astra', 'gpt-5.6-luna')
STAGES = (('stage20', 'stage20_scoring_plan.json'), ('bounded115', 'scoring_plan.json'))


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def run(args):
    return subprocess.run(args, cwd=REPO, check=True, capture_output=True, text=True)


def relative(path):
    return str(path.relative_to(REPO))


def git_commit(paths, message):
    paths = [relative(p) for p in paths]
    run(['git', 'add', '--', *paths])
    dirty = run(['git', 'status', '--porcelain', '--', *paths]).stdout.strip()
    if dirty:
        run(['git', 'commit', '--only', '-m', message, '--', *paths])


def atomic_json(path, item):
    temp = path.with_suffix('.new')
    analysis.write_json(temp, item)
    os.replace(temp, path)


def finish(stage, study, plan_file, selected, logs):
    from deadline_brief import publish

    out = study / (stage + '_results')
    if out.is_dir():
        if (out / 'report.pdf').exists():
            return out
        raise ValueError('Incomplete published directory: ' + str(out))
    with TemporaryDirectory(dir=study) as td:
        temp = Path(td)
        specs = []
        locked = []
        for model, path in logs.items():
            snap = temp / (model + '.jsonl')
            with path.open() as inp, snap.open('x') as target:
                for line in inp:
                    if json.loads(line)['request'] in selected:
                        target.write(line)
            locked.append(snap)
            specs.append(f'{model}={snap}')
        graded = temp / 'scored'
        analysis.score(SimpleNamespace(plan=plan_file, log=specs, frame=study / 'frame', output_dir=graded))
        (graded / 'locked_predictions').mkdir()
        for snap in locked:
            snap.rename(graded / 'locked_predictions' / snap.name)
        publish(graded)
        graded.rename(out)
    return out


def tick(study, spool, commit, last_commit):
    for model in MODELS:
        run([sys.executable, str(BENCH / 'isolated.py'), 'collect', '--study', str(study),
             '--spool', str(spool), '--model', model])
    logs = {m: study / 'models' / m / 'predictions.jsonl' for m in MODELS}
    stage20 = set((study / 'stage20_requests.txt').read_text().splitlines())
    full = stage20 | set((study / 'extension95_requests.txt').read_text().splitlines())
    seen = {m: analysis.index(p, 'request') for m, p in logs.items()}
    for model, answers in seen.items():
        if not answers.keys() <= full:
            raise ValueError(f'Unrecognized logged request for {model}')
    status_path = study / 'collection_status.json'
    old = json.loads(status_path.read_text()) if status_path.exists() else {}
    status = {'models': list(MODELS), 'predictions': {}, 'completed_reports': []}
    finished = []
    for stage, filename in STAGES:
        ids = stage20 if stage == 'stage20' else full
        status['predictions'][stage] = {
            'required_per_model': len(ids),
            'received': {m: len(ids & set(rows)) for m, rows in seen.items()},
        }
        if all(ids <= rows.keys() for rows in seen.values()):
            path = finish(stage, study, study / filename, ids, logs)
            status['completed_reports'].append(stage)
            finished.append(path)
    prior = {k: v for k, v in old.items() if k != 'last_progress_utc'}
    changed = status != prior
    status['last_progress_utc'] = now() if changed else old['last_progress_utc']
    if changed:
        atomic_json(status_path, status)
    atomic_json(spool / 'heartbeat.json', {'checked_utc': now(), **status})
    report_arrived = status['completed_reports'] != old.get('completed_reports', [])
    elapsed = time.monotonic() - last_commit
    done = len(finished) == len(STAGES)
    if commit and (elapsed >= 120 or report_arrived or done):
        git_commit([status_path, *logs.values(), *finished],
                   'Seal completed seller readout' if report_arrived else 'Checkpoint isolated eBay predictions')
        last_commit = time.monotonic()
    if changed:
        print(now(), status['predictions'], 'reports:', status['completed_reports'], flush=True)
    return last_commit, done


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study', type=Path, default=REPO / 'runs/deadline')
    parser.add_argument('--spool', type=Path, required=True)
    parser.add_argument('--commit', action='store_true', help='Commit only these two logs, status and completed reports.')
    parser.add_argument('--interval', type=int, default=20)
    parser.add_argument('--once', action='store_true')
    args = parser.parse_args()
    study, spool = args.study.resolve(), args.spool.resolve()
    with (spool / 'watch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        last_commit = -float('inf')
        while True:
            try:
                last_commit, done = tick(study, spool, args.commit, last_commit)
            except Exception as exc:
                if isinstance(exc, subprocess.CalledProcessError):
                    explanation = exc.stderr.strip() or str(exc)
                else:
                    explanation = str(exc)
                print(now(), 'Collection error:', explanation, flush=True)
                atomic_json(spool / 'heartbeat.json', {'checked_utc': now(), 'failed_check': explanation})
                if args.once:
                    raise
                done = False
            if done or args.once:
                return
            time.sleep(args.interval)


if __name__ == '__main__':
    main()
