"""Export isolated Harbor tasks with human outcomes in the separate verifier sandbox."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import sys
from urllib.parse import urlsplit

import infer
from predict import prompt, validate
from valk_grade_metric import ARMS

OUT = "/tmp/ebaybench-results"
HERE = Path(__file__).resolve().parent


def read_index(path, key):
    records = {}
    with path.open() as file:
        for line in file:
            r = json.loads(line)
            if r[key] in records:
                raise ValueError(f"Duplicate {key} in {path.name}")
            records[r[key]] = r
    return records


def prepare(a):
    from valkyrie.sdk.harbor_dataset import (
        HarborTask,
        Verifier,
        ScoreType,
        dataset_problems,
        write_dataset,
    )
    from valkyrie.sdk.models.agents import AgentContract
    from infer_valk import BASE_IMAGE

    manifest = json.loads((a.frame / "manifest.json").read_text())
    for file in ("assignments.jsonl", "requests.jsonl", "answer_key.jsonl"):
        if (
            hashlib.sha256((a.frame / file).read_bytes()).hexdigest()
            != manifest["frozen_sha256"][file]
        ):
            raise ValueError(f"Frozen checksum mismatch: {file}")
    assign = read_index(a.frame / "assignments.jsonl", "request")
    jobs = read_index(a.frame / "requests.jsonl", "request")
    if set(assign) != set(jobs):
        raise ValueError("Assignment and request IDs differ")
    cases = sorted({x["case"] for x in assign.values()})
    if a.cases:
        subset = a.cases.read_text().splitlines()
        if len(set(subset)) != len(subset) or not set(subset) <= set(cases):
            raise ValueError("Duplicate or unknown case in case roster")
        cases = sorted(subset)
    if a.limit_cases is not None:
        if manifest["split"] not in ("dev", "development") or a.limit_cases < 1:
            raise ValueError(
                "Use a sealed case roster to select a test subset; --limit-cases is development-only"
            )
        cases = cases[: a.limit_cases]
    index = {c: i + 1 for i, c in enumerate(cases)}
    if not index:
        raise ValueError("No selected cases")
    key = read_index(a.frame / "answer_key.jsonl", "case")
    endpoint = a.endpoint or infer.PRESETS[a.provider][1]
    url = urlsplit(endpoint or "")
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
    ):
        raise ValueError("Supply a complete provider HTTPS generation URL")
    if a.effort and infer.PRESETS[a.provider][0] == "anthropic":
        raise ValueError("Unsupported effort option for this transport")
    flags = [
        "--provider",
        a.provider,
        "--endpoint",
        endpoint,
        "--model",
        a.model,
        "--key-env",
        "EBAYBENCH_MODEL_TOKEN",
        "--max-output-tokens",
        str(a.max_output_tokens),
        "--jobs",
        "1",
    ]
    if a.temperature is not None:
        flags += ["--temperature", str(a.temperature)]
    if a.effort:
        flags += ["--effort", a.effort]
    agent_name = "ebaybench-grade-" + infer.sha(infer.packed(flags))[:12]
    a.out.mkdir(parents=True, exist_ok=False)
    agent = a.out / agent_name
    for file in ("benchmark/infer.py", "pilots/src/predict.py"):
        dest = agent / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(infer.ROOT / file, dest)
    contract = dict(
        name=agent_name,
        install_cmd="true",
        final_output=OUT,
        egress_allowlist=[url.hostname],
        run_cmd=f'python3 /bundle/{agent_name}/benchmark/infer.py --requests "{{problem_statement_path}}" --out {OUT} '
        + shlex.join(flags),
    )
    (agent / "contract.yaml").write_text(json.dumps(contract, indent=2) + "\n")
    AgentContract.from_directory(agent)
    verifier_files = {
        name: (HERE / name).read_bytes()
        for name in ("infer.py", "valk_grade.py", "valk_grade_metric.py")
    }
    verifier_files["predict.py"] = (infer.ROOT / "pilots/src/predict.py").read_bytes()
    fields = {"category", "ask", "offer"}
    masks = [0] * len(index)
    tasks = []
    for rid, assignment in assign.items():
        case = assignment["case"]
        if case not in index:
            continue
        job = jobs[rid]
        actual = key[case]
        if (
            set(job) != {"request", "target", "prior"}
            or set(job["target"]) != fields
            or any(set(h) != fields | {"action", "counter"} for h in job["prior"])
            or job["target"] != {k: actual[k] for k in fields}
            or infer.sha(prompt(job)) != assignment["prompt_sha256"]
            or job["target"]["ask"] <= 0
        ):
            raise ValueError(f"Model-visible schema, prompts or human key disagree: {rid}")
        validate(json.dumps(dict(action=actual["action"], counter_price=actual["counter"])))
        secret = dict(
            request=rid,
            prompt_sha256=assignment["prompt_sha256"],
            case_index=index[case],
            arm_index=ARMS.index(assignment["condition"]),
            model=a.model,
            api=infer.PRESETS[a.provider][0],
            action=actual["action"],
            counter=actual["counter"],
            ask=actual["ask"],
        )
        bit = 1 << secret["arm_index"]
        if masks[index[case] - 1] & bit:
            raise ValueError("Duplicate condition for case")
        masks[index[case] - 1] |= bit
        name = "offer-" + rid
        tasks.append(
            HarborTask(
                task_id=name,
                name="ebaybench/" + name,
                instruction=infer.packed(job) + "\n",
                environment_image=BASE_IMAGE,
                agent_timeout_sec=600,
                artifacts=[OUT + "/predictions.jsonl"],
                verifier=Verifier(
                    image=BASE_IMAGE,
                    command="python3 /tests/valk_grade.py verify",
                    files=verifier_files | {"key.json": infer.packed(secret)},
                ),
            )
        )
    if set(masks) - {7, 31}:
        raise ValueError("Each target needs all three or all five conditions")
    definitions = {
        "terminal": "The provider returned a terminal HTTP response.",
        "missing": "No trustworthy provider response for this request.",
        "invalid": "A terminal provider response failed the prediction schema.",
        "action_correct": "Predicted action equals the recorded manual seller action.",
        "actual_counter": "Seller countered on this offer.",
        "counter_hit": "Both the seller and the model countered.",
        "price_error_pct_ask": "Absolute counter price error divided by the listing price, times 100. Only when both countered.",
    }
    dataset = a.out / "dataset"
    write_dataset(
        dataset,
        tasks,
        metric=(HERE / "valk_grade_metric.py")
        .read_text()
        .replace("EXPECTED_ARM_MASKS = ()", f"EXPECTED_ARM_MASKS = {tuple(masks)!r}", 1),
        score_types={
            k: ScoreType(unit="percent" if k == "price_error_pct_ask" else "count", description=v)
            for k, v in definitions.items()
        },
    )
    problems = dataset_problems(dataset)
    if problems:
        raise ValueError(problems)
    print(
        f'Validated {len(tasks)} one-context tasks, {len(cases)} cases, split {manifest["split"]}. Agent: {agent}'
    )


def adjudicate(key, path):
    evidence = None
    malformed = False
    reason = None
    try:
        if path.is_file():
            lines = [x for x in path.read_text().splitlines() if x.strip()]
            if len(lines) != 1:
                raise ValueError("Expected exactly one terminal artifact")
            r = json.loads(lines[0])
            if (
                r["request"] != key["request"]
                or r["model"] != key["model"]
                or r["prompt_sha256"] != key["prompt_sha256"]
                or not 200 <= r["http"] < 300
                or not isinstance(r["provider_body"], str)
            ):
                raise ValueError("Provider evidence or identity mismatch")
            evidence = r
        else:
            reason = "missing prediction artifact"
    except (KeyError, TypeError, ValueError, OSError) as exc:
        reason = str(exc)
    prediction = None
    if evidence is not None:
        try:
            prediction = validate(infer.answer(json.loads(evidence["provider_body"]), key["api"]))
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            malformed = True
            reason = str(exc)
    returned = evidence is not None
    actual = key["action"] == "counter"
    hit = bool(actual and prediction and prediction["action"] == "counter")
    scores = dict(
        terminal=int(returned),
        missing=int(not returned),
        invalid=int(malformed),
        action_correct=int(bool(prediction and prediction["action"] == key["action"])),
        actual_counter=int(actual),
        counter_hit=int(hit),
    )
    if hit:
        scores["price_error_pct_ask"] = (
            100 * abs(prediction["counter_price"] - key["counter"]) / key["ask"]
        )
    meta = dict(
        request=key["request"],
        human_action=key["action"],
        prediction=prediction,
        error=reason,
        artifact_status="valid" if prediction else "invalid" if malformed else "missing",
        raw_provider_body_sha256=infer.sha(evidence["provider_body"]) if returned else None,
    )
    details = dict(
        status="success" if returned else "error",
        scores={k: {"value": v} for k, v in scores.items()},
        metadata=meta,
    )
    rewards = scores | dict(case_index=key["case_index"], arm_index=key["arm_index"])
    details["metric_context"] = rewards
    return details, rewards


def verify(a):
    details, rewards = adjudicate(json.loads(a.key.read_text()), a.predictions)
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output / "details.json").write_text(json.dumps(details, allow_nan=False) + "\n")
    (a.output / "reward.json").write_text(json.dumps(rewards, allow_nan=False) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("prepare")
    q.add_argument("--frame", type=Path, required=True)
    q.add_argument("--out", type=Path, required=True)
    q.add_argument("--model", required=True)
    q.add_argument("--provider", choices=infer.PRESETS, required=True)
    q.add_argument("--endpoint")
    g = q.add_mutually_exclusive_group()
    g.add_argument("--cases", type=Path)
    g.add_argument("--limit-cases", type=int)
    q.add_argument("--max-output-tokens", type=int, default=1024)
    q.add_argument("--temperature", type=float)
    q.add_argument("--effort")
    v = sub.add_parser("verify")
    v.add_argument("--key", type=Path, default=Path("/tests/key.json"))
    v.add_argument("--predictions", type=Path, default=Path(OUT) / "predictions.jsonl")
    v.add_argument("--output", type=Path, default=Path("/logs/verifier"))
    args = p.parse_args()
    (prepare if args.cmd == "prepare" else verify)(args)
