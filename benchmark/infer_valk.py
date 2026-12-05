"""Prepare a blinded Valkyrie/Modal job and collect its records. Upload is explicit."""
import argparse
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

from infer import ROOT, PRESETS, load_inputs, packed, sha


BASE_IMAGE = "python:3.12-slim@sha256:a6e34c598f2467ed0e9a8d349809fcd8b5c603269512df273a0bb1784edc11b1"
REMOTE_OUT = "/tmp/ebaybench-results"
METRIC = """import argparse, json
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument('-i', type=Path)
p.add_argument('-o', type=Path)
args = p.parse_args()
scores = [json.loads(line) or {} for line in args.i.read_text().splitlines() if line.strip()]
args.o.write_text(json.dumps({'complete_shard_fraction': sum(r.get('complete', 0) for r in scores) / max(1, len(scores))}))
"""
VERIFY = """import json
from pathlib import Path
expected = json.loads(Path('/tests/expected.json').read_text())
output = Path('/tmp/ebaybench-results/predictions.jsonl')
seen = {}
ok = False
if output.is_file():
    rows = [json.loads(s) for s in output.read_text().splitlines() if s.strip()]
    seen = {r['request']: r['prompt_sha256'] for r in rows if r['status'] in ('valid','invalid')}
    ok = len(rows) == len(seen) and expected == seen
logs = Path('/logs/verifier')
logs.mkdir(parents=True, exist_ok=True)
(logs / 'reward.json').write_text(json.dumps({'complete': int(ok)}))
(logs / 'details.json').write_text(json.dumps({'status':'success', 'scores':{'complete':{'value':int(ok)}}, 'metadata':{'expected':len(expected),'terminal':len(seen)}}))
"""


def prepare(a):
    from valkyrie.sdk.harbor_dataset import (
        HarborTask,
        ScoreType,
        Verifier,
        dataset_problems,
        write_dataset,
    )
    from valkyrie.sdk.models.agents import AgentContract

    frozen = load_inputs(a.requests)
    rows = [json.loads(line) for line in a.requests.read_text().splitlines() if line.strip()]
    features = {"ask", "offer", "category"}
    for r in rows:
        if (
            set(r) != {"request", "target", "prior"}
            or set(r["target"]) != features
            or any(set(h) - (features | {"action", "counter"}) for h in r["prior"])
        ):
            raise ValueError("Unexpected input fields. Package only the blinded frame.")
    endpoint = a.endpoint or PRESETS[a.provider][1]
    extras = []
    for name, value in (("effort", a.effort), ("temperature", a.temperature)):
        if value is not None:
            extras.extend(["--" + name, str(value)])
    if a.json_object:
        extras.append("--json-object")
    flags = [
        "--provider",
        a.provider,
        "--model",
        a.model,
        "--jobs",
        str(a.jobs),
        "--rpm",
        str(a.rpm),
        "--max-output-tokens",
        str(a.max_output_tokens),
        "--key-env",
        "EBAYBENCH_MODEL_TOKEN",
        *extras,
    ]
    if a.endpoint:
        flags.extend(["--endpoint", a.endpoint])
    if not endpoint:
        raise ValueError("Set the full model endpoint.")
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "benchmark/infer.py"),
            "--requests",
            str(a.requests),
            "--out",
            "/tmp/unused",
            "--check",
            *flags,
        ],
        stdout=subprocess.DEVNULL,
        check=True,
    )
    a.out.mkdir(parents=True, exist_ok=False)
    tasks = []
    for offset in range(0, len(rows), a.shard_size):
        shard = rows[offset : offset + a.shard_size]
        expected = {x["id"]: x["prompt_sha256"] for x in frozen[offset : offset + a.shard_size]}
        task_id = f"shard-{offset:07}"
        tasks.append(
            HarborTask(
                task_id=task_id,
                name=f"ebaybench/{task_id}",
                instruction="\n".join(map(packed, shard)) + "\n",
                environment_image=a.image,
                agent_timeout_sec=a.task_minutes * 60,
                artifacts=[REMOTE_OUT + "/predictions.jsonl"],
                verifier=Verifier(
                    image=a.image,
                    command="python3 /tests/completeness.py",
                    files={"completeness.py": VERIFY, "expected.json": packed(expected)},
                ),
            )
        )
    data_dir = a.out / "dataset"
    write_dataset(
        data_dir,
        tasks,
        metric=METRIC,
        score_types={
            "complete": ScoreType(
                unit="fraction",
                description="All blinded request IDs have one terminal response. This is transport completeness.",
            )
        },
    )
    problems = dataset_problems(data_dir)
    if problems:
        raise ValueError(problems)
    agent_name = "ebaybench-" + sha(packed(flags))[:12]
    agent_dir = a.out / agent_name
    for file in ("benchmark/infer.py", "pilots/src/predict.py"):
        target = agent_dir / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / file, target)
    run_cmd = (
        "python3 /bundle/"
        + agent_name
        + '/benchmark/infer.py --requests "{problem_statement_path}" '
        + "--out "
        + REMOTE_OUT
        + " "
        + shlex.join(flags)
    )
    contract = dict(
        name=agent_name,
        install_cmd="true",
        run_cmd=run_cmd,
        final_output=REMOTE_OUT,
        egress_allowlist=[urlsplit(endpoint).hostname],
    )
    (agent_dir / "contract.yaml").write_text(json.dumps(contract, indent=2) + "\n")
    AgentContract.from_directory(agent_dir)
    print(
        f"Validated {len(rows)} frozen requests, {len(tasks)} shards, agent {agent_dir}.\n"
        "Run one shard on the development frame to measure time, then submit the test frame. No upload performed."
    )


def collect(a):
    expected = {r["id"]: r["prompt_sha256"] for r in load_inputs(a.requests)}
    merged = {}
    runtime_config = None
    files = sorted(a.download.rglob("predictions.jsonl"))
    for file in files:
        cfg = json.loads((file.parent / "settings.json").read_text())
        config_hash = sha(packed(cfg))
        cfg.pop("prompt_set_sha256")
        cfg.pop("request_count")
        if cfg["model"] != a.model or (runtime_config and cfg != runtime_config):
            raise ValueError(f"Mixed model/settings: {file}")
        runtime_config = cfg
        for line in file.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            rid = row["request"]
            if (
                rid in merged
                or rid not in expected
                or row["model"] != a.model
                or row["prompt_sha256"] != expected[rid]
                or row["config_sha256"] != config_hash
                or row["status"] not in ("valid", "invalid")
            ):
                raise ValueError(f"Duplicate, unknown or inconsistent response: {rid} in {file}")
            merged[rid] = line
    if len(expected) != len(merged):
        raise ValueError(f"Incomplete model export: {len(merged)}/{len(expected)} terminal responses.")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("x") as f:
        for rid in sorted(merged):
            print(merged[rid], file=f)
    print(f"Collected {len(merged)} unique terminal records across {len(files)} shard directories.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="cmd", required=True)
    q = subs.add_parser("prepare")
    q.add_argument("--provider", choices=PRESETS, required=True)
    q.add_argument("--endpoint")
    q.add_argument("--image", default=BASE_IMAGE)
    q.add_argument("--shard-size", type=int, default=200)
    q.add_argument("--jobs", type=int, default=8)
    q.add_argument(
        "--rpm", type=float, default=30, help="Per-shard rate limit; multiply by active shard count."
    )
    q.add_argument("--max-output-tokens", type=int, default=2048)
    q.add_argument("--task-minutes", type=int, default=60)
    q.add_argument("--effort")
    q.add_argument("--temperature", type=float)
    q.add_argument("--json-object", action="store_true")
    c = subs.add_parser("collect")
    c.add_argument("--download", type=Path, required=True)
    for sub in (q, c):
        sub.add_argument("--requests", type=Path, required=True)
        sub.add_argument("--out", type=Path, required=True)
        sub.add_argument("--model", required=True)
    a = p.parse_args()
    if a.cmd == "prepare" and min(a.shard_size, a.task_minutes) < 1:
        p.error("Shard size and timeout must be positive.")
    (prepare if a.cmd == "prepare" else collect)(a)
