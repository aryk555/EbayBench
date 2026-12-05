"""Prepare blinded single-respondent calls or collect JSON returned by hosted Codex sessions."""
from pathlib import Path
from hashlib import sha256
import argparse, json, sys, os
import fcntl
import time
from tempfile import NamedTemporaryFile
from datetime import datetime, timezone
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'pilots/src'))
from predict import prompt, validate
def lines(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def stamp(p):
    return datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','collect']);ap.add_argument('--study',type=Path,required=True);ap.add_argument('--spool',type=Path,required=True)
    ap.add_argument('--model');args=ap.parse_args();d=args.study;sp=args.spool
    req={r['request']:r for r in lines(d/'frame/requests.jsonl')}
    hashes={r['request']:r['prompt_sha256'] for r in lines(d/'frame/assignments.jsonl')}
    first=(d/'stage20_requests.txt').read_text().splitlines()
    rest=(d/'extension95_requests.txt').read_text().splitlines()
    key=lambda x: sha256(('24306/order/'+x).encode()).hexdigest()
    order=sorted(first,key=key)+sorted(rest,key=key)
    assert len(order)==len(set(order))==len(req) and set(order)==set(req)
    schedule=[dict(session=f'b{i:04d}',request=rid,prompt_sha256=hashes[rid]) for i,rid in enumerate(order,1)]
    if args.mode=='prepare':
        (sp/'cards').mkdir(parents=True,exist_ok=True)
        for m in ['gpt-6.2-astra','gpt-5.6-luna']:(sp/m).mkdir(exist_ok=True)
        for r in schedule:
            s=prompt(req[r['request']]);assert sha256(s.encode()).hexdigest()==r['prompt_sha256']
            p=sp/'cards'/(r['session']+'.txt')
            if p.exists():assert p.read_text()==s
            else:p.write_text(s)
        (d/'isolated_schedule.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in schedule))
        return
    assert args.model in ['gpt-6.2-astra','gpt-5.6-luna']
    responses=[]
    for r in schedule:
        p=sp/args.model/(r['session']+'.json')
        if not p.exists() or time.time()-p.stat().st_mtime<1:continue
        raw=p.read_text().strip()
        if not raw:continue
        try:validate(raw);kind='valid'
        except (ValueError,TypeError):kind='invalid'
        responses.append(dict(**r,raw=raw,kind=kind,model=args.model,utc=stamp(p),interface='Codex isolated respondent',reasoning_effort='low'))
    output=d/'models'/args.model;output.mkdir(parents=True,exist_ok=True)
    dest=output/'predictions.jsonl'
    # A second collector may run from an interactive dashboard at the same time.
    # Re-read the current log before replacing it, and retain any newly sealed rows.
    with (sp / (args.model + '.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old={r['request']:r for r in lines(dest)} if dest.exists() else {}
        for r in responses:
            if r['request'] in old:
                assert r==old[r['request']], 'Previously sealed response was changed'
            old[r['request']]=r
        responses=[old[r['request']] for r in schedule if r['request'] in old]
        rendered=''.join(json.dumps(x)+'\n' for x in responses)
        if not dest.exists() or dest.read_text()!=rendered:
            with NamedTemporaryFile('w', dir=output, delete=False) as temp:
                temp.write(rendered)
            os.replace(temp.name,dest)
    print(args.model,len(responses),'of',len(req),sum(r['kind']=='valid' for r in responses),'valid')
if __name__=='__main__':main()
