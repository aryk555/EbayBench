"""Check the isolated human-action verifier on an exported real development dataset, offline."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def golden(dataset, out):
    tasks = sorted(dataset.glob("*/tests/key.json"))
    selected = {}
    for p in tasks:
        key = json.loads(p.read_text())
        selected.setdefault(key["action"], (p, key))
    if "counter" not in selected or not {"accept", "decline"} & selected.keys():
        raise ValueError("Export the documented three real development cases.")
    other = selected["accept"] if "accept" in selected else selected["decline"]
    cases = [
        ("correct", other, None),
        ("wrong", other, "wrong"),
        ("price", selected["counter"], "price"),
        ("invalid", other, "invalid"),
        ("missing", other, "missing"),
    ]
    values = {}
    for label, (key_file, key), kind in cases:
        expected = key["action"]
        record = dict(action=expected, counter_price=key["counter"])
        if kind == "wrong":
            record = dict(action="decline" if expected == "accept" else "accept", counter_price=None)
        if kind == "price":
            record["counter_price"] = round(key["counter"] - 2, 2)
        choice = json.dumps(record) if kind != "invalid" else "I would probably accept."
        # Construct a fabricated transport for verifier QA only. Each key and
        # listing price comes from the historical development split.
        body = (
            {"choices": [{"message": {"content": choice}}]}
            if key["api"] == "chat"
            else (
                {"content": [{"type": "text", "text": choice}]}
                if key["api"] == "anthropic"
                else {
                    "status": "completed",
                    "output": [
                        {"type": "message", "content": [{"type": "output_text", "text": choice}]}
                    ],
                }
            )
        )
        with tempfile.TemporaryDirectory() as temp:
            artifact = Path(temp) / "predictions.jsonl"
            if kind != "missing":
                artifact.write_text(
                    json.dumps(
                        dict(
                            request=key["request"],
                            model=key["model"],
                            prompt_sha256=key["prompt_sha256"],
                            http=200,
                            provider_body=json.dumps(body),
                        )
                    )
                    + "\n"
                )
            destination = out / label
            subprocess.run(
                [
                    sys.executable,
                    str(key_file.parent / "valk_grade.py"),
                    "verify",
                    "--key",
                    str(key_file),
                    "--predictions",
                    str(artifact),
                    "--output",
                    str(destination),
                ],
                check=True,
                cwd=temp,
            )
            details = json.loads((destination / "details.json").read_text())
            r = json.loads((destination / "reward.json").read_text())
            assert details["metric_context"] == r
            assert details["metadata"]["artifact_status"] == (
                "missing" if kind == "missing" else "invalid" if kind == "invalid" else "valid"
            )
            assert r["action_correct"] == int(kind in (None, "price"))
            assert r["terminal"] == int(kind != "missing") and r["invalid"] == int(kind == "invalid")
            assert r["counter_hit"] == int(kind == "price")
            if kind == "price":
                assert abs(r["price_error_pct_ask"] - 200 / key["ask"]) < 1e-10
            else:
                assert "price_error_pct_ask" not in r
            values[label] = r
    # Each fixture represents a separate alternative for one real request.
    # A metric receiving only one observed task must withhold cohort accuracy.
    stream = out / "single-reward.jsonl"
    stream.write_text(json.dumps(values["correct"]) + "\n")
    measure = out / "partial-metric.json"
    subprocess.run(
        [sys.executable, str(dataset / "metric.py"), "-i", str(stream), "-o", str(measure)], check=True
    )
    result = json.loads(measure.read_text())
    assert result["overall_missing"] == len(tasks) - 1 and "overall_action_accuracy_pct" not in result
    frame = {int(r["case_index"]): {} for r in (json.loads(t.read_text()) for t in tasks)}
    baseline = {k: v for k, v in values["correct"].items() if k not in ("case_index", "arm_index")}
    for task in tasks:
        key = json.loads(task.read_text())
        frame[key["case_index"]][key["arm_index"]] = dict(
            baseline, case_index=key["case_index"], arm_index=key["arm_index"]
        )
    stream.write_text("".join(json.dumps(r) + "\n" for arms in frame.values() for r in arms.values()))
    subprocess.run(
        [sys.executable, str(dataset / "metric.py"), "-i", str(stream), "-o", str(measure)], check=True
    )
    result = json.loads(measure.read_text())
    assert result["overall_action_accuracy_pct"] == 100 and result["paired5_n"] == len(frame)
    print(
        f"Offline verifier QA passed. Correct action = 1, wrong action = 0, invalid = 1 incorrect, missing = 1 outstanding. Real counter {selected['counter'][1]['counter']:.2f} USD, ask {selected['counter'][1]['ask']:.2f} USD, fixture error 2.00 USD = {values['price']['price_error_pct_ask']:.5f}% (n=1)."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    golden(a.dataset.resolve(), a.output.resolve())
