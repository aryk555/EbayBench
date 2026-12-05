"""Run and replay a cost-limited Claude evaluation on the identical frozen deadline cards."""
import argparse
from collections import Counter
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import format_lane
import hosted
from infer import answer, body, packed, sha
from predict import prompt, validate

BASE = hosted.RUNS / "claude"
FRAME = hosted.RUNS / "deadline/frame"
MODEL = "claude-opus-5-5"
CAP = 2048


def load(path):
    return json.loads(path.read_text())


def stages():
    return hosted.get_lanes("deadline")[2]


def replay(folder, cards):
    settings = load(folder / "settings.json")
    expected = {"provider":"anthropic","model":MODEL,"api":"anthropic","endpoint":"https://api.anthropic.com/v1/messages",
                "output_mode":"anthropic-schema","max_output_tokens":CAP,"temperature":None,"effort":"low","json_object":False}
    if any(settings.get(k) != v for k,v in expected.items()):
        raise ValueError("Claude provider or settings differ from registration.")
    prompts = {c["request"]:prompt(c) for c in cards}
    if settings["prompt_set_sha256"] != sha(packed([(rid,sha(p)) for rid,p in prompts.items()])):
        raise ValueError("Frozen Claude prompt roster changed.")
    result = {}
    for row in hosted.rows(folder / "predictions.jsonl"):
        rid = row["request"]
        if rid in result or rid not in prompts or row["prompt_sha256"] != sha(prompts[rid]):
            raise ValueError("Unexpected or repeated Claude request.")
        if row["sent_body_sha256"] != sha(packed(body(settings,prompts[rid]))) or row["config_sha256"] != sha(packed(settings)):
            raise ValueError("Claude HTTP request hash differs.")
        env = json.loads(row["provider_body"])
        if env.get("model") != MODEL or not env.get("id") or not 200 <= row["http"] < 300:
            raise ValueError("Missing original Anthropic reply.")
        raw = answer(env,"anthropic")
        try:
            parsed = validate(raw)
        except (KeyError,TypeError,ValueError):
            parsed = None
        if raw != row["raw"] or (row["kind"]=="valid") != (parsed is not None):
            raise ValueError("The original Claude response disagrees with the saved decision.")
        result[rid] = row
    return result


def qualify():
    cards, arms = format_lane.sample_dev()
    raw = replay(BASE/"dev",cards)
    counts = Counter(arms[rid] for rid,r in raw.items() if r["kind"]=="valid")
    passed = len(raw)==90 and sum(counts.values())>=89 and min(counts[a] for a in format_lane.ARMS)>=29
    hosted.save(BASE/"qualification.json",dict(received=len(raw),valid_per_arm=counts,passed=passed,
        native_sha256=hosted.digest(BASE/"dev/predictions.jsonl")))
    if not passed:
        raise ValueError("Claude did not pass the predeclared development validity test.")


def cost(row):
    usage = json.loads(row["provider_body"])["usage"]
    if usage.get("cache_creation_input_tokens") or usage.get("cache_read_input_tokens"):
        raise ValueError("Unexpected cache charges under the frozen no-cache configuration.")
    return 4*usage["input_tokens"] + 20*usage["output_tokens"]  # millionths of one USD


def reserve(cards):
    # The full output limit plus a deliberately high uncached input allowance for this text-only payload.
    return sum(20*CAP + 4*(4096+len(prompt(c).encode())) for c in cards)


def publish(path):
    if os.getenv("GITHUB_ACTIONS") != "true": return
    path = path.relative_to(hosted.ROOT)
    subprocess.run(["git","add",str(path)],cwd=hosted.ROOT,check=True)
    if subprocess.run(["git","diff","--cached","--quiet"],cwd=hosted.ROOT).returncode == 0: return
    subprocess.run(["git","commit","-m","Checkpoint Claude benchmark responses and usage"],cwd=hosted.ROOT,check=True)
    for _ in range(6):
        if subprocess.run(["git","pull","--rebase","origin","main"],cwd=hosted.ROOT).returncode==0 and subprocess.run(
                ["git","push","origin","HEAD:main"],cwd=hosted.ROOT).returncode==0: return
    raise RuntimeError("Unable to publish the ledger before the next paid call.")


def run(stage, max_dollars, *, groups=None, output_base=BASE, previous_cost=None):
    qualify()
    cap = int(Decimal(str(max_dollars))*1_000_000)
    ledger_file = output_base/"usage.json"
    dev_cost = sum(cost(row) for row in hosted.rows(BASE/"dev/predictions.jsonl"))
    if previous_cost is not None:
        dev_cost = previous_cost
    ledger = load(ledger_file) if ledger_file.exists() else {"development_micro_usd":dev_cost,"attempts":[]}
    if ledger["development_micro_usd"] != dev_cost:
        raise ValueError("Development cost changed.")
    for name, group in (stages() if groups is None else groups):
        if groups is None and (stage == "stage20") != name.startswith("stage20-"):
            continue
        for k in range(0,len(group),10):
            cards = group[k:k+10]
            folder = output_base/"test"/name/f"part-{k//10}"
            folder.mkdir(parents=True,exist_ok=True)
            path = folder/"requests.jsonl"
            data = "".join(packed(c)+"\n" for c in cards)
            if path.exists() and path.read_text() != data: raise ValueError("Claude shard changed.")
            path.write_text(data)
            old = replay(folder,cards) if (folder/"predictions.jsonl").exists() else {}
            missing = [c for c in cards if c["request"] not in old]
            if not missing: continue
            held = dev_cost + sum(a.get("charge_micro_usd",a["reserve_micro_usd"]) for a in ledger["attempts"])
            ceiling = reserve(missing)
            if held + ceiling > cap:
                print(f"Spend ceiling reached before another paid shard. Conservatively accounted USD {held/1e6:.3f}.")
                return False
            event = {"shard":str(folder.relative_to(output_base)),"request_ids":[c["request"] for c in missing],
                     "reserve_micro_usd":ceiling}
            ledger["attempts"].append(event)
            hosted.save(ledger_file,ledger)
            publish(ledger_file)
            cmd = [sys.executable,"-u",str(hosted.ROOT/"benchmark/infer.py"),"--provider","anthropic","--model",MODEL,
                   "--max-output-tokens",str(CAP),"--output-mode","anthropic-schema","--effort","low","--requests",str(path),
                   "--out",str(folder),"--attempts","1","--jobs","5","--rpm","45","--timeout","180"]
            result = subprocess.run(cmd).returncode
            completed = replay(folder,cards) if (folder/"predictions.jsonl").exists() else {}
            event["returned"] = sum(c["request"] in completed for c in missing)
            event["charge_micro_usd"] = sum(cost(completed[c["request"]]) if c["request"] in completed else reserve([c])
                                           for c in missing)
            hosted.save(ledger_file,ledger)
            publish(output_base)
            if result or len(completed)!=len(cards):
                raise RuntimeError("Incomplete Claude shard; every returned answer is preserved.")
    return True


def score(stage):
    import analysis
    from hosted_diagnostics import produce, appendix
    from hosted_brief import NAMES, publish as brief
    qualify()
    accepted = []
    for name,group in stages():
        if stage=="stage20" and not name.startswith("stage20-"): continue
        for i in range(0,len(group),10):
            folder=BASE/"test"/name/f"part-{i//10}";cards=group[i:i+10]
            responses=replay(folder,cards)
            if len(responses)!=len(cards): raise ValueError("Incomplete sealed roster.")
            accepted.extend(responses.values())
    dest=BASE/"results"/stage
    dest.parent.mkdir(parents=True,exist_ok=True)
    plan=BASE/(stage+"-plan.json")
    with TemporaryDirectory(dir=dest.parent) as td:
        temp=Path(td); logs=temp/"predictions.jsonl"
        logs.write_text("".join(packed(r)+"\n" for r in accepted))
        if dest.exists():
            old=load(dest/"audit.json")
            if old["predictions_sha256"]!=hosted.digest(logs): raise ValueError("Sealed source changed.")
            return
        result=temp/"scored"
        analysis.score(SimpleNamespace(frame=FRAME,plan=plan,log=[MODEL+"="+str(logs)],output_dir=result))
        logs.rename(result/"predictions.jsonl")
        summary=load(result/"results.json")
        diag=produce(result,summary,{MODEL:result/"predictions.jsonl"})
        with (result/"report.md").open("a") as f: f.write(appendix(diag))
        (result/"README.md").write_text((result/"report.md").read_text())
        NAMES[MODEL]="Claude Opus 5.5"
        brief(result,stage,diag,configuration="Claude Opus 5.5, native JSON schema and low reasoning effort.")
        hosted.save(result/"audit.json",dict(model=MODEL, predictions_sha256=hosted.digest(result/"predictions.jsonl"),
                     plan_sha256=hosted.digest(plan),records=len(accepted), inputs=hosted.digest(FRAME/"requests.jsonl"),
                     outputs={f.name:hosted.digest(f) for f in result.iterdir() if f.is_file()}))
        result.rename(dest)
    publish(BASE)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task",choices=("qualify","run","score"));parser.add_argument("--stage",choices=("stage20","deadline"),default="stage20")
    parser.add_argument("--max-dollars",type=Decimal,default=Decimal("10"))
    args=parser.parse_args()
    if args.task=="qualify": qualify()
    elif args.task=="run":
        if not run(args.stage,args.max_dollars): sys.exit(3)
    else:score(args.stage)
