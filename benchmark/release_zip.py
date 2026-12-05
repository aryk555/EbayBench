"""Build an offline release from a Git commit and verified raw receipts for its scored cohorts."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PREFIX='EbayBench/'
CREDENTIAL=re.compile(rb'(?:-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[0-9A-Za-z]{32,}|github_pat_[0-9A-Za-z_]{50,}|sk-(?:proj-|live-|ant-)?[0-9A-Za-z_-]{32,}|AKIA[0-9A-Z]{16})')


def insist(test,message):
    if not test:
        raise ValueError(message)


def digest(file):
    with file.open('rb') as inp:
        return hashlib.file_digest(inp,'sha256').hexdigest()


def safe_name(s):
    p=PurePosixPath(s)
    insist(not p.is_absolute() and '..' not in p.parts and '\\' not in s,'Unsafe release path.')
    return p


def include(name):
    p=safe_name(name)
    if p.name.startswith('.env') or any(v in {'.git','raw','cache','__pycache__','node_modules','.venv'} for v in p.parts):
        return False
    if p.suffix.lower() in {'.gz','.tgz','.zip','.sqlite','.db','.gguf','.pkl','.key','.pem','.p12','.pyc','.bundle','.sync'}:
        return False
    if name.startswith('pilots/partial/'):
        return False
    if p.parts[:2]==('runs','hosted') or (p.parts[:1]==('runs',) and 'models' in p.parts):
        return False
    if p.parts[:2]==('runs','sensitivity') and any(v.startswith(('test-','dev-')) for v in p.parts):
        return False
    if p.parts[:3]==('runs','format-repair','test'):
        return False
    return p.name not in ('collection_status.json',)


def snapshot(stage,commit):
    git=subprocess.Popen(['git','archive','--format=tar',commit],cwd=ROOT,stdout=subprocess.PIPE)
    with tarfile.open(fileobj=git.stdout,mode='r|') as archive:
        for src in archive:
            if not src.isfile() or not include(src.name):
                continue
            target=stage/safe_name(src.name)
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(src) as f, target.open('xb') as out:
                shutil.copyfileobj(f,out)
    insist(git.wait()==0,'Git snapshot failed.')


def materialize_receipts(stage,commit):
    # A sealed per-model snapshot is a concatenation of the exact selected byte
    # ranges recorded against original shard paths. Recover raw data from that
    # copy even when a collection log in the worktree has continued growing.
    public=defaultdict(list)
    settings={}
    proof_files=sorted((stage/'runs').rglob('source_proof.json'))
    for proof_path in proof_files:
        proof=json.loads(proof_path.read_text())
        for name,expected in proof['outputs_sha256'].items():
            file=proof_path.parent/safe_name(name)
            insist(file.is_file() and digest(file)==expected,'Unverified readout file: '+str(file))
        if 'models' in proof:
            sources=[(proof_path.parent,info) for info in proof['models'].values()]
        else:
            sources=[(proof_path.parent/f'cap{cap}',info) for cap,info in proof['caps'].items()]
        for output,info in sources:
            locked=[p for p in (output/'locked_predictions').glob('*.jsonl') if digest(p)==info['snapshot_sha256']]
            # The separately qualified GLM run can exceed Git's single-file limit.
            # The original requests are disjoint complete shards. Verify their bytes
            # and their concatenated hash without creating a second archive copy.
            if not locked and proof_path.relative_to(stage).as_posix().startswith(
                    'runs/format-repair/standalone-glm/results/'):
                combined = hashlib.sha256()
                for source in info['sources']:
                    name = safe_name(source['path']).as_posix()
                    insist(name.startswith('runs/format-repair/standalone-glm/test/') and
                           name.endswith('/predictions.jsonl'), 'Unknown standalone GLM receipt path.')
                    source_file = stage / name
                    count = 0
                    shard = hashlib.sha256()
                    with source_file.open('rb') as receipts:
                        for line in receipts:
                            count += 1
                            shard.update(line)
                            combined.update(line)
                    insist(count == source['selected_rows'] and shard.hexdigest() == source['selected_bytes_sha256'],
                           'Standalone GLM shard differs from its sealed projection: ' + name)
                    cfg = str(PurePosixPath(name).with_name('settings.json'))
                    settings[cfg] = source['settings_sha256']
                insist(combined.hexdigest() == info['snapshot_sha256'], 'Standalone GLM snapshot digest mismatch.')
                continue
            insist(len(locked)==1,'Cannot identify a unique sealed raw snapshot.')
            with locked[0].open('rb') as raw:
                for source in info['sources']:
                    name=safe_name(source['path']).as_posix()
                    insist(name.startswith('runs/') and name.endswith('/predictions.jsonl'),'Unexpected public receipt path.')
                    chunk=[raw.readline() for _ in range(source['selected_rows'])]
                    insist(all(x for x in chunk) and hashlib.sha256(b''.join(chunk)).hexdigest()==source['selected_bytes_sha256'],
                           'Raw original shard projection hash does not match '+name)
                    public[name].append(chunk)
                    if 'settings_sha256' in source:
                        cfg=str(PurePosixPath(name).with_name('settings.json'))
                        insist(settings.setdefault(cfg,source['settings_sha256'])==source['settings_sha256'],'Conflicting source settings.')
                insist(not raw.read(1),'Extra bytes in sealed raw snapshot.')
    for name,chunks in public.items():
        # Prefer the longest nested stage first for exact collection order.
        per_id={}
        for chunk in sorted(chunks,key=len,reverse=True):
            for line in chunk:
                rid=json.loads(line)['request']
                insist(per_id.setdefault(rid,line)==line,'Conflicting first response for '+rid)
        for chunk in chunks:
            selected={json.loads(v)['request'] for v in chunk}
            insist([v for k,v in per_id.items() if k in selected]==chunk,'Incompatible source-order proofs for '+name)
        path=stage/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('wb') as f:
            f.writelines(per_id.values())
    for name,expected in settings.items():
        # Settings can first arrive as an external runner receipt alongside a Git
        # checkpoint. The source proof commits their checksum in either case.
        local=ROOT/name
        if local.is_file() and digest(local)==expected:
            data=local.read_bytes()
        else:
            data=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        insist(hashlib.sha256(data).hexdigest()==expected,'Unverified provider settings: '+name)
        target=stage/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    return [p.parent.relative_to(stage).as_posix() for p in proof_files],sum(len(v) for v in public.values())


def scan(file):
    if file.suffix.lower() in {'.py','.md','.yml','.yaml','.csv','.txt','.json','.jsonl','.html'}:
        with file.open('rb') as f:
            for line in f:
                insist(not CREDENTIAL.search(line),'Potential credential detected in '+file.name)


def make(output,rev,verify):
    commit=subprocess.check_output(['git','rev-parse','--verify',rev+'^{commit}'],cwd=ROOT,text=True).strip()
    with TemporaryDirectory() as temp:
        root=Path(temp);stage=root/'bundle';stage.mkdir()
        snapshot(stage,commit)
        publications,_=materialize_receipts(stage,commit)
        summary={'git_commit':commit,'verified_readout_directories':publications,
                 'upstream_data':'Official NBER archives are external. The release contains compact derived frames and selected pilot audit rows.'}
        (stage/'RELEASE.json').write_text(json.dumps(summary,indent=2)+'\n')
        # Prefer an independently verified multi-model result using the corrected format.
        preferred = [
            'runs/format-repair/results/direct/three_direct_expanded_results',
            'runs/format-repair/results/direct/five_direct_deadline_results',
            'runs/format-repair/results/direct/modal_only_deadline_results',
            'runs/format-repair/results/direct/five_direct_stage20_results',
            'runs/deadline/six_stage20_results',
            'runs/deadline/stage20_four_models_results',
        ]
        readout = next(name for name in preferred if name in publications)
        headline = json.loads((stage / readout / 'results.json').read_text())
        nmodels, offers, sellers = len(headline['models']), headline['offers'], headline['sellers']
        serving = 'corrected response format' if '/direct/' in readout else 'original serving configuration' 
        latest='\n'.join(f'- [{p}/]({p}/)' for p in publications)
        start=f"""# EbayBench offline release

The featured {serving} comparison includes {nmodels} models, {offers:,} opening offers and {sellers:,} real sellers. Each model saw five earlier decisions by the real seller, five from a matched seller, or no examples. The human seller's recorded action is the answer key.

[Two-page report]({readout}/report.pdf) · [Scoring and output validity]({readout}/README.md) · [Accuracy graph]({readout}/accuracy.png) · [Original pilot demonstration](docs/demo-stage20.mp4)

## Reproduce the scores offline

Use Python 3.11+ and install the reporting dependencies once. From the extracted EbayBench directory run:

```sh
python3 -m pip install -r benchmark/report-requirements.txt
python3 benchmark/grade_hosted.py stage20 --require-complete
python3 benchmark/readouts.py
```

The first grading command verifies the saved output hashes, reconstructs every selected original request body, checks the provider response envelopes and compares the sealed raw replies. To regenerate all stage-20 scores and charts, rename the existing publication directory and run the command again. The included case_scores.csv, numerical results JSON and structured invalid-output diagnostics reproduce from the same raw replies. PDF file metadata can vary across renders.

The supplemental Modal history-length study has its own fixed roster and fresh calls at 5, 10, 15 and 20 examples. It uses 201 identical targets. See `runs/format-repair/history-length/plan.json` and the `results/` subdirectory for any completed checkpoints.

The SHA256SUMS file covers every other packaged file. Run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. The source commit is `{commit}`. The archive excludes Git history, credentials and the large upstream downloads. Each published result identifies its sealed inputs. Frozen unscored frames are supplied for future runs. The compact selected pilot source extracts permit auditing the original cases. The complete authors' codebook and source downloads are available on the [NBER data page](https://www.nber.org/research/data/best-offer-sequential-bargaining).

## Published source-verified readouts

{latest}

The archived pilot reports are under `pilots/`. The frozen frames, blinded assignments, chronological histories, private joins for auditing and answer keys are under `runs/`. The hosted source settings, exact selected raw envelopes and proof hashes are under `runs/hosted/` and each report's `locked_predictions/` and `source_proof.json`. Codex isolated session settings appear on each raw prediction. Score a new cohort only after all its registered predictions are present.
"""
        verified_claude=[]
        for cohort in ("stage20","deadline"):
            audit_file=stage/"runs/claude/results"/cohort/"audit.json"
            if audit_file.is_file():
                audit=json.loads(audit_file.read_text())
                for name,expected in audit["outputs"].items():
                    insist(digest(audit_file.parent/name)==expected,"Claude output differs: "+name)
                verified_claude.append(cohort)
        start += "\n## Additional independently replayed comparisons\n\n"
        for panel in sorted((stage/"runs/original-five").rglob("results.json")):
            rel=panel.parent.relative_to(stage)
            d=json.loads(panel.read_text())
            start+=f"- [{len(d['models'])} models on {d['offers']} identical offers]({rel}/report.pdf)\n"
        for cohort in verified_claude:
            start+=f"- Reproduce Claude's action and counter-price grades with `python benchmark/replay_claude_release.py {cohort}`.\n"
        curves=stage/"runs/format-repair/history-length/summary/67-sellers/report.pdf"
        if curves.is_file():
            start+=f"- [The 201-offer history-length study]({curves.relative_to(stage)}). Reproduce with `python benchmark/history_curve.py score --provider deepseek`, substituting qwen or kimi as needed.\n"
        (stage/'START_HERE.md').write_text(start)
        files=sorted(p for p in stage.rglob('*') if p.is_file())
        for f in files:scan(f)
        (stage/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.relative_to(stage).as_posix()}\n' for p in files))
        out=root/'release.zip'
        with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for p in sorted(f for f in stage.rglob('*') if f.is_file()):
                info=zipfile.ZipInfo(PREFIX+p.relative_to(stage).as_posix(),(1980,1,1,0,0,0))
                info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED
                with p.open('rb') as src,z.open(info,'w') as dst:shutil.copyfileobj(src,dst)
        if verify:check(out,root/'extracted')
        output.parent.mkdir(parents=True,exist_ok=True)
        atomic=output.with_suffix('.zip.partial');shutil.copyfile(out,atomic);atomic.replace(output)
        print(f'{output}: {len(files)+1} files, {output.stat().st_size:,} bytes, SHA256 {digest(output)}')


def check(zip_path,target):
    with zipfile.ZipFile(zip_path) as z:
        insist(z.testzip() is None,'ZIP checksum failed.')
        for entry in z.infolist():safe_name(entry.filename)
        z.extractall(target)
    folder=target/'EbayBench'
    rows=(folder/'SHA256SUMS').read_text().splitlines()
    names=set()
    for row in rows:
        h,name=row.split('  ',1);names.add(name)
        insist(digest(folder/safe_name(name))==h,'Extracted file hash mismatch: '+name)
    actual={p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
    insist(actual==names|{'SHA256SUMS'},'Archive file list differs from the manifest.')
    final=folder/'runs/deadline/stage20_four_models_results'
    reference=target/'original_results'
    final.rename(reference)
    subprocess.run([sys.executable,'benchmark/grade_hosted.py','stage20','--require-complete'],cwd=folder,check=True)
    for name in ['results.json','case_scores.csv','output_diagnostics.json','report.md','README.md']:
        insist(digest(final/name)==digest(reference/name),'Fresh regrade differs: '+name)
    expected=json.loads((reference/'source_proof.json').read_text())
    observed=json.loads((final/'source_proof.json').read_text())
    insist(observed['models']==expected['models'] and observed['scoring_plan_sha256']==expected['scoring_plan_sha256'],
           'Fresh source proofs differ.')
    subprocess.run([sys.executable,'benchmark/readouts.py'],cwd=folder,check=True)
    print('Clean extraction verified every SHA256 and exactly reproduced 720 predictions, all case scores, numeric results and raw provider proofs.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',required=True,type=Path)
    cli.add_argument('--commit',default='HEAD')
    cli.add_argument('--verify',action='store_true',help='Freshly extract and independently regenerate the four-model report before publishing.')
    opts=cli.parse_args();make(opts.output,opts.commit,opts.verify)
