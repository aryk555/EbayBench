"""Build the allowlisted submission ZIP and replay it after extraction."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import zipfile

import analysis
import numpy as np
from infer import answer
from predict import prompt, validate

ROOT = Path(__file__).resolve().parents[1]
CLAUDE = "claude-opus-5-5"
MAIN = "runs/original-five/hackathon"
EXPECTED = {"gpt-6.2-astra", "gpt-5.6-luna", "deepseek-ai/DeepSeek-V4.1-Flash-1017",
            "Qwen/Qwen3.8-2.4T-A95B", "moonshotai/Kimi-K3.1-Pro", CLAUDE}
FORBIDDEN = re.compile(rb'(?i)(?:[\w.-]+\.modal\.(?:run|host)|[\w.+-]+@[\w.-]+\.[a-z]{2,}|/U[s]ers/[^/\s]+/|/home/r[u]nner/|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[a-z0-9]{32,}|github_pat_[a-z0-9_]{50,}|sk-(?:proj-|live-|ant-)?[a-z0-9_-]{32,}|AKIA[a-z0-9]{16})')


def need(ok, message):
    if not ok:
        raise ValueError(str(message))


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return analysis.digest(path)


def copy(src, dest, expected=None):
    if expected is not None:
        need(sha(src) == expected, f"Source digest differs: {src.name}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def readout(stage, relative, frame, plan, proof_digest):
    folder = ROOT / relative
    is_claude = relative.startswith("runs/claude/")
    proof_path = folder / ("audit.json" if is_claude else "source_proof.json")
    need(sha(proof_path) == proof_digest, "Report proof differs: " + relative)
    proof = load(proof_path)
    hashes = proof["outputs" if is_claude else "outputs_sha256"]
    dest = stage / relative
    for filename in ("results.json", "case_scores.csv", "output_diagnostics.json"):
        copy(folder/filename, dest/filename, hashes[filename])
    stats = load(dest/"results.json")
    local_plan = folder/"scoring_plan.json"
    src_plan = local_plan if local_plan.exists() else ROOT/plan
    copy(src_plan, dest/"scoring_plan.json", stats["scoring_plan_sha256"])
    logs = {}
    for model, entries in stats["log_fingerprints"].items():
        entry, = entries
        name = entry["file"]
        need(Path(name).name == name, "Unexpected log name")
        target = dest/"receipts"/name
        if is_claude:
            copy(folder/"predictions.jsonl", target, hashes["predictions.jsonl"])
        elif (folder/"locked_predictions"/name).is_file():
            copy(folder/"locked_predictions"/name, target, hashes["locked_predictions/"+name])
        else:
            need("standalone-glm" in relative and name == "glm.jsonl", "Missing sealed model log")
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("wb") as f:
                for source in proof["models"][model]["sources"]:
                    shard = ROOT/source["path"]
                    need(sha(shard) == source["selected_bytes_sha256"], "GLM shard changed")
                    f.write(shard.read_bytes())
        need(sha(target) == entry["sha256"], "Sealed model bytes differ: " + model)
        logs[model] = target.relative_to(stage).as_posix()
    return dict(folder=relative, frame=frame, logs=logs, source_proof_sha256=proof_digest)


def history_input(stage, source):
    import history_curve
    batch = history_curve.design()
    rows = [dict(card=card, assignment=a) for group in batch for card,a in group]
    key = analysis.index(history_curve.FRAME/"answer_key.jsonl", "case")
    for r in rows:
        r["key"] = {field:key[r["assignment"]["case"]][field] for field in ("seller","stratum","action")}
    design = stage/"history/design.jsonl"
    design.parent.mkdir(parents=True, exist_ok=True)
    design.write_text("".join(json.dumps(r, separators=(",",":"))+"\n" for r in rows))
    summaries = {}
    for relative, expected in source.items():
        if "history-length" not in relative:
            continue
        path = ROOT/relative
        copy(path, stage/relative, expected)
        summary = load(path)
        if "sources" in summary:
            shards = [(ROOT/key/"predictions.jsonl", value) for key,value in summary["sources"].items()]
        else:
            base, tail = relative.split("/results/",1)
            profile, provider, _, _ = tail.split("/")
            base = ROOT/base/"predictions"/profile/provider
            shards = [(base/f"batch-{i:02d}"/"predictions.jsonl", value)
                      for i,value in enumerate(summary["raw_receipts_sha256"])]
        archived = []
        for i,(path,expected) in enumerate(shards):
            target = stage/"history/receipts"/path.relative_to(ROOT).parent/"predictions.jsonl"
            copy(path,target,expected)
            archived.append(target.relative_to(stage).as_posix())
        summaries[relative] = archived
    need(len(summaries) == 5, "Expected four 201-offer history panels and the 30-offer GLM panel")
    return summaries


def verify_native(row):
    if "provider_body" in row:
        need(200 <= row["http"] < 300, "Nonterminal HTTP response")
        native = json.loads(row["provider_body"])
        kind = "anthropic" if row["model"] == CLAUDE else "chat"
        try:
            raw = answer(native, kind)
        except (ValueError, KeyError, TypeError, IndexError):
            raw = None
        need(raw == row.get("raw") and native.get("model") == row.get("returned_model"),
             "Native envelope disagrees with the saved response")
    else:
        need(row.get("interface") == "Codex isolated respondent" and bool(row["session"]),
             "Unrecognized isolated response")
    try:
        predicted = validate(row["raw"])
    except (ValueError, KeyError, TypeError):
        predicted = None
    need(("valid" if predicted is not None else "invalid") == row["kind"], "Validity mismatch")
    return predicted["action"] if predicted else "invalid"


def regrade_history(folder, relative, paths, design):
    result = load(folder/relative)
    forecasts = {}
    cases = set()
    for p in paths:
        for row in analysis.lines(folder/p):
            info = design[row["request"]]
            a,card = info["assignment"], info["card"]
            need(row["model"] == result["model"] and row["prompt_sha256"] ==
                 hashlib.sha256(prompt(card).encode()).hexdigest() == a["prompt_sha256"], "History prompt or model mismatch")
            k = (a["case"],a["source"],a["n"])
            need(k not in forecasts, "Duplicated history assignment")
            forecasts[k] = verify_native(row)
            cases.add(k[0])
    cs = sorted(cases)
    keys = {v["assignment"]["case"]:v["key"] for v in design.values()}
    bs = analysis.SellerBootstrap([keys[c] for c in cs],np.ones(len(cs)),20000,24306)
    mask = np.ones(len(cs),dtype=bool)
    need(len(cs) == result["offers"] and len({keys[c]["seller"] for c in cs}) == result["sellers"], "History cohort mismatch")
    lengths = (5,10) if result["model"] == CLAUDE else (5,10,15,20)
    need(len(forecasts) == len(cs)*len(lengths)*2, "Incomplete history cohort")
    hits, valid = {}, {}
    for n in lengths:
        for arm in ("own","matched"):
            pred = [forecasts[c,arm,n] for c in cs]
            h = np.array([int(p==keys[c]["action"]) for c,p in zip(cs,pred)])
            hits[arm,n] = h
            valid[arm,n] = sum(p!="invalid" for p in pred)
            if result["model"] != CLAUDE:
                need(result["lengths"][str(n)][arm] == dict(correct=int(h.sum()),valid=valid[arm,n]),"History action count differs")
    if result["model"] == CLAUDE:
        need(cs == result["case_ids"] and sum(valid.values()) == result["valid"] and len(forecasts)==result["received"],"Claude roster or validity differs")
        need(result["correct"]=={f"{s}{n}":int(h.sum()) for (s,n),h in hits.items()},"Claude history counts differ")
        own = hits["own",10]-hits["own",5]
        match = hits["matched",10]-hits["matched",5]
        contrasts = {"own10_minus_own5":own,"matched10_minus_matched5":match,
                     "change_in_seller_specific_gain":own-match}
        contrasts.update({f"own_minus_matched_at_{n}":hits["own",n]-hits["matched",n] for n in lengths})
        need({k:bs.estimate(v,mask) for k,v in contrasts.items()}==result["comparisons"],"Claude seller intervals differ")
    else:
        base = hits["own",5]-hits["matched",5]
        for n in lengths:
            rec = result["lengths"][str(n)]
            g = hits["own",n]-hits["matched",n]
            need(rec["seller_gain"]==bs.estimate(g,mask) and
                 rec["own_change_vs_five"]==bs.estimate(hits["own",n]-hits["own",5],mask,3) and
                 rec["gain_change_vs_five"]==bs.estimate(g-base,mask,3), "History interval differs")
    print(f"Replayed {len(forecasts):,} history responses for {result['model']} on {len(cs)} offers.")


def compare_results(actual_file, reference_file):
    if sha(actual_file) == sha(reference_file):
        return
    actual, expected = load(actual_file), load(reference_file)
    # Replaying the 2,934-offer replication with NumPy 2.3.5 on Apple Silicon
    # shifts four percentile endpoints by at most one offer. Compare every
    # other field exactly and report the precise endpoints that differ.
    need(expected["offers"] == 2934, "Regraded numerical report differs: " + str(reference_file))
    model, = expected["models"]
    allowed = {
        "deepseek-ai/DeepSeek-V4.1-Flash-1017": [("own5_minus_matched5",1),("own5_minus_none",1)],
        "Qwen/Qwen3.8-2.4T-A95B": [("own5_minus_matched5",0)],
        "moonshotai/Kimi-K3.1-Pro": [("own5_minus_none",1)],
    }
    for contrast,i in allowed[model]:
        ref = expected["models"][model]["paired"][contrast]["bootstrap_95_pp"][i]
        bounds = actual["models"][model]["paired"][contrast]["bootstrap_95_pp"]
        need(abs(bounds[i]-ref) <= 100/2934 + 1e-9, "Replication interval moved by more than one offer")
        if bounds[i] != ref:
            print(f"{model} {contrast} percentile {i}: reproduced {bounds[i]:.5f}, published {ref:.5f} pp")
        bounds[i] = ref
    need(actual == expected, "Additional replication discrepancy: " + str(reference_file))


def replay(folder):
    manifest = load(folder/"RELEASE.json")
    for line in (folder/"SHA256SUMS").read_text().splitlines():
        checksum,name = line.split("  ",1)
        need(sha(folder/name) == checksum, "Archive digest differs: "+name)
    with tempfile.TemporaryDirectory() as tmp:
        for i,panel in enumerate(manifest["graded_panels"]):
            source = folder/panel["folder"]
            logs = []
            for model,relative in panel["logs"].items():
                path=folder/relative
                for row in analysis.lines(path):
                    verify_native(row)
                logs.append(model+"="+str(path))
            out = Path(tmp)/str(i)
            analysis.score(SimpleNamespace(frame=folder/panel["frame"], plan=source/"scoring_plan.json",
                                           log=logs,output_dir=out))
            need(sha(out/"case_scores.csv") == sha(source/"case_scores.csv"), "Regraded cases differ")
            compare_results(out/"results.json", source/"results.json")
    design={v["card"]["request"]:v for v in analysis.lines(folder/"history/design.jsonl")}
    for path,shards in manifest["history_panels"].items():
        regrade_history(folder,path,shards,design)
    print("Every embedded file hash, all registered panel scores, individual responses and history contrasts verified.")


def build(output, commit):
    from pypdf import PdfReader
    base = ROOT/MAIN
    sources = load(base/"sources.json")
    need(sources["full_offers"]==345 and set(sources["full_models"])==EXPECTED and
         sources["nested_offers"]==60 and set(sources["nested_models"])==EXPECTED|{"zai-org/GLM-5.3-Flash"},
         "The complete six-model and nested seven-model panels are required.")
    need(len(PdfReader(base/"report.pdf").pages)==2, "Expected two-page final brief")
    follow = sources["followup_results_sha256"]
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)/"EbayBench"
        for name in ("benchmark/analysis.py","benchmark/infer.py","benchmark/hackathon_package.py","pilots/src/predict.py",
                     "docs/scoring.md","docs/output-repair.md","docs/full-trial-plan.pdf","docs/demo-stage20.mp4",
                     "runs/claude/history-length/plan.json","runs/claude/protocol.json",
                     "runs/format-repair/history-length/plan.json","runs/deadline/six_deadline_plan.json"):
            copy(ROOT/name,stage/name)
        for frame_name in ("deadline","expanded"):
            frame = f"runs/{frame_name}/frame"
            for path in (ROOT/frame).iterdir():
                if path.name in ("answer_key.jsonl","requests.jsonl","assignments.jsonl","history_links.jsonl","history_records.jsonl","manifest.json"):
                    copy(path,stage/frame/path.name)
        for directory,names in ((MAIN,("sources.json","report.pdf","page-1.png","page-2.png")),
                                ("runs/original-five/checkpoints/deadline-6-models",("results.json","accuracy.png")),
                                ("runs/original-five/stage20",("results.json","accuracy.png"))):
            for name in names:
                copy(ROOT/directory/name,stage/directory/name)
        panels = []
        for which,stage_name in (("full_proofs","deadline"),("nested_proofs","stage20")):
            for relative,checksum in sources[which].items():
                plan = (f"runs/claude/{stage_name}-plan.json" if relative.startswith("runs/claude/") else
                        f"runs/deadline/direct_five_{stage_name}_plan.json")
                panels.append(readout(stage,relative,"runs/deadline/frame",plan,checksum))
        replication = "runs/original-five/replication/results.json"
        copy(ROOT/replication,stage/replication,follow[replication])
        rep=load(ROOT/replication)
        for model,prov in rep["proofs"].items():
            panels.append(readout(stage,prov["source"],"runs/expanded/frame",None,prov["source_proof_sha256"]))
        history = history_input(stage,follow)
        meta = dict(source_commit=commit,graded_panels=panels,history_panels=history,full_models=sorted(EXPECTED),
                    original_offers=345,nested_offers=60,replication_offers=rep["offers"])
        analysis.write_json(stage/"RELEASE.json",meta)
        (stage/"README.md").write_text("""# EbayBench competition submission

[Read the two-page report](runs/original-five/hackathon/report.pdf) · [Full 345-offer results and comparisons](runs/original-five/checkpoints/deadline-6-models/results.json) · [Full accuracy chart](runs/original-five/checkpoints/deadline-6-models/accuracy.png) · [Seven models on the nested 60 offers](runs/original-five/stage20/results.json)

Six models each predicted 345 offers under three conditions. The independent replication covers 2,934 offers. Four models completed the 201-offer history-length comparison; GLM completed the nested 30-offer comparison.

## Reproduce the results

Use Python 3.11 or later with NumPy 2.3.5. From the extracted EbayBench directory, run these commands. Once NumPy is installed, replay works offline.

```sh
python3 -m pip install numpy==2.3.5
python3 benchmark/hackathon_package.py replay
```

Replay verifies SHA-256 checksums, reconstructs prompt hashes, checks responses against native envelopes where available, and repeats the frozen grader for every constituent panel. It compares every response-level CSV byte for byte. The 345- and 60-offer numerical results are checked byte for byte. In the 2,934-offer replication, an Apple Silicon replay differed at four 95% bootstrap interval endpoints by at most 0.035 percentage points. Replay prints any such differences and checks every other numerical field exactly. It also reproduces the paired history-length counts and seller-bootstrap intervals from the individual responses. For Claude this includes all four source-by-length conditions.

The release manifest lists each registered scoring plan's directory, model receipt files and source-proof digest. The two case frames include blinded model inputs, evaluation keys and donor histories. Native replies are in each result panel's receipts directory and in history/receipts. SHA256SUMS covers every other member. The Git commit in RELEASE.json identifies the source implementation and private serving records. [Study data and codebook](https://www.nber.org/research/data/best-offer-sequential-bargaining)
""")
        files = sorted(p for p in stage.rglob("*") if p.is_file())
        for p in files:
            if p.suffix in (".py",".json",".jsonl",".csv",".md",".txt"):
                need(not FORBIDDEN.search(p.read_bytes()),"Private address or credential in "+str(p.relative_to(stage)))
        (stage/"SHA256SUMS").write_text("".join(f"{sha(p)}  {p.relative_to(stage).as_posix()}\n" for p in files))
        archive = Path(tmp)/"release.zip"
        with zipfile.ZipFile(archive,"w") as z:
            for p in sorted(f for f in stage.rglob("*") if f.is_file()):
                item=zipfile.ZipInfo("EbayBench/"+p.relative_to(stage).as_posix(),(1980,1,1,0,0,0))
                item.compress_type=zipfile.ZIP_DEFLATED
                item.create_system=3
                item.external_attr=0o100644<<16
                with p.open("rb") as src,z.open(item,"w") as dst:
                    shutil.copyfileobj(src,dst)
        with zipfile.ZipFile(archive) as z:
            need(z.testzip() is None,"ZIP checksum error")
            z.extractall(Path(tmp)/"extracted")
        extracted=Path(tmp)/"extracted/EbayBench"
        subprocess.run([sys.executable,"-B","benchmark/hackathon_package.py","replay"],cwd=extracted,check=True)
        output.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as atomic:
            with archive.open("rb") as src:shutil.copyfileobj(src,atomic)
        Path(atomic.name).replace(output)
        print(f"{output.name}  {sha(output)}  {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("build","replay"))
    parser.add_argument("--output",type=Path)
    parser.add_argument("--commit")
    args=parser.parse_args()
    if args.task=="replay":
        replay(ROOT)
    else:
        if not args.output or not args.commit or not re.fullmatch("[0-9a-f]{40}",args.commit):
            parser.error("build requires --output FILE --commit SHA")
        build(args.output,args.commit)
