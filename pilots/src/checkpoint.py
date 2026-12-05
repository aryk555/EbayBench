"""Score the first 20 preordered cases only after all five predictions exist for each."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import sys

from predict import ROOT, MODEL, prompt, validate
from score import records
from length_sessions import STUDY

def write(path, rows):
    path.write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in rows))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("model",choices=["astra","luna"])
    ap.add_argument("--work",type=Path,default=Path("work"))
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    out=args.output
    out.mkdir(parents=True,exist_ok=True)
    sample=out/"data"
    sample.mkdir(exist_ok=True)
    assignments=[r for r in records(STUDY/"data/assignments.jsonl") if int(r["case"][1:])<=20]
    keep={r["request"] for r in assignments}
    inputs=[r for r in records(STUDY/"data/requests.jsonl") if r["request"] in keep]
    assert len(assignments)==len(keep)==len(inputs)==100
    texts={r["request"]:prompt(r) for r in inputs}
    pred=[]
    if args.model=="astra":
        plan=json.loads((STUDY/"run/schedule.json").read_text())
        previous={r["request"]:r for r in records(ROOT/"run/predictions.jsonl")}
        for r in plan:
            if r["request"] not in keep:continue
            if r.get("reused_request"):
                row=previous[r["reused_request"]].copy()
                row.update(request=r["request"],reused_request=r["reused_request"])
            else:
                p=args.work/"replies"/(r["session"]+".json")
                raw=p.read_text().strip()
                row=dict(request=r["request"],model=MODEL,reasoning_effort="low",raw=raw,
                         prediction=validate(raw),prompt_sha256=r["prompt_sha256"],
                         utc=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat())
            pred.append(row)
    else:
        for r in json.loads((ROOT/"model_comparison/schedule.json").read_text()):
            if r["request"] not in keep:continue
            p=args.work/"compare"/args.model/(r["session"]+".json")
            raw=p.read_text().strip()
            pred.append(dict(**r,model="gpt-5.6-luna",reasoning_effort="low",raw=raw,
                             prediction=validate(raw),utc=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat()))
    assert len(pred)==100 and {r["request"] for r in pred}==keep
    for r in pred:
        validate(r["raw"])
        assert r["prompt_sha256"]==sha256(texts[r["request"]].encode()).hexdigest()
    write(out/"predictions.jsonl",pred)
    write(sample/"requests.jsonl",inputs)
    write(sample/"assignments.jsonl",assignments)
    # Only now open the real outcomes of the 20 selected cases for grading.
    cases={a["case"] for a in assignments}
    write(sample/"answer_key.jsonl",[r for r in records(STUDY/"data/answer_key.jsonl") if r["case"] in cases])
    subprocess.run([sys.executable,str(ROOT/"src/score.py"),"--sample",str(sample),"--predictions",str(out/"predictions.jsonl"),"--output",str(out/"results.json")],check=True,stdout=subprocess.DEVNULL)
    stats=json.loads((out/"results.json").read_text())
    print(stats["model"],stats["offers"],{a:m["correct"] for a,m in stats["metrics"].items()})
    print(stats["paired"]["own20_minus_matched20"],stats["paired"]["own20_minus_own3"])
if __name__=="__main__":
    main()
