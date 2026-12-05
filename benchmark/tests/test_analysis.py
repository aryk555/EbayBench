"""Regression checks on real, already-scored five-example Astra responses."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import analysis as a


def write_lines(path, rows):
    path.write_text("".join(json.dumps(v) + "\n" for v in rows))


class AnalysisChecks(unittest.TestCase):
    def test_weighting_and_whole_seller_resampling(self):
        keys = [
            dict(seller=s, stratum=st) for s, st in (("s", "standard"), ("d", "deep")) for _ in range(3)
        ]
        weights = np.array([3, 3, 3, 1, 1, 1])
        sampler = a.SellerBootstrap(keys, weights, 2000, 24306)
        score = sampler.estimate(np.array([1, 1, 1, -1, -1, -1]), np.ones(6, dtype=bool))
        self.assertEqual(score["difference_pp"], 50)
        self.assertEqual(score["bootstrap_95_pp"], [50, 50])
        # Each stratum contains one independent seller. A row-level bootstrap would spuriously vary.
        score = sampler.estimate(np.array([1, 0, 1, -1, 1, 0]), np.ones(6, dtype=bool))
        self.assertEqual(score["bootstrap_95_pp"], [50, 50])

    def test_deep_comparisons_and_counter_price_denominators(self):
        # Arithmetic-only fixture. These values are never written to benchmark results.
        keys, mapping, prompts, predictions = [], {}, {}, {}
        model = "fixture"
        for case, seller, stratum, correct_action in [
            ("a", "one", "standard", "accept"),
            ("b", "two", "deep", "counter"),
        ]:
            keys.append(
                dict(
                    case=case,
                    seller=seller,
                    stratum=stratum,
                    weight=1,
                    ask=100,
                    offer=60,
                    action=correct_action,
                    counter=80 if correct_action == "counter" else None,
                    category="Fixture",
                )
            )
            mapping[case] = {}
            for arm in a.ARMS if stratum == "deep" else a.BASE:
                rid = case + arm
                mapping[case][arm] = rid
                predictions[rid] = {"action": "accept", "counter_price": None}
                prompts[rid] = {"prior": [dict(ask=100, offer=60, action="accept", counter=None)]}
        for arm, price in [("none", 70), ("matched20", 85), ("own20", 80)]:
            predictions["b" + arm] = {"action": "counter", "counter_price": price}
        settings = dict(
            scope="checkpoint",
            models=[model],
            primary_model=model,
            bootstrap_draws=2000,
            bootstrap_seed=24306,
        )
        summary, _ = a.grade(settings, keys, {model: predictions}, mapping, prompts)
        metrics = summary["models"][model]
        self.assertEqual(metrics["arms"]["own20"]["total"], 1)
        self.assertEqual(metrics["paired"]["own20_minus_own5"]["difference_pp"], 100)
        self.assertEqual(
            metrics["paired"]["change_in_seller_specific_gain_20_minus_5"]["difference_pp"], 0
        )
        self.assertEqual(
            metrics["arms"]["matched20"]["counter_prices"]["shared_20"],
            {"n": 1, "median_abs_pct_ask": 5, "mean_abs_pct_ask": 5},
        )
        self.assertEqual(metrics["arms"]["own5"]["counter_prices"]["conditional"]["n"], 0)
        self.assertEqual(metrics["arms"]["none"]["by_actual_action"]["decline"]["accuracy_pct"], None)

    def test_actual_five_example_cases_and_completeness(self):
        original = a.REPO / "pilots"
        jobs = a.index(original / "data/requests.jsonl", "request")
        assignments = list(a.lines(original / "data/assignments.jsonl"))
        keep = {
            r["case"]
            for r in assignments
            if r["condition"] == "own" and len(jobs[r["request"]]["prior"]) == 5
        }
        links = [
            dict(
                **{k: v for k, v in r.items() if k != "condition"},
                condition=r["condition"] + ("" if r["condition"] == "none" else "5"),
            )
            for r in assignments
            if r["case"] in keep
        ]
        ids = {r["request"] for r in links}
        keys = [
            dict(**k, stratum="standard", weight=1)
            for k in a.lines(original / "data/answer_key.jsonl")
            if k["case"] in keep
        ]
        predictions = [r for r in a.lines(original / "run/predictions.jsonl") if r["request"] in ids]
        self.assertEqual(len(keys), 13)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            frame = root / "frame"
            frame.mkdir()
            write_lines(frame / "requests.jsonl", [jobs[rid] for rid in sorted(ids)])
            write_lines(frame / "assignments.jsonl", links)
            write_lines(frame / "answer_key.jsonl", keys)
            donor_map = [r for r in a.lines(original / "data/history_links.jsonl") if r["case"] in keep]
            write_lines(frame / "history_links.jsonl", donor_map)
            model = "gpt-6.2-astra"
            args = SimpleNamespace(
                frame=frame,
                models=[model],
                cases=None,
                scope="checkpoint",
                draws=2000,
                primary_model=model,
                seed=24306,
                output=root / "plan.json",
            )
            a.freeze(args)
            plan = json.loads(args.output.read_text())
            pred_path = root / "results.jsonl"
            write_lines(pred_path, predictions[:-1])
            original_digest = a.digest

            def check_access(path):
                self.assertNotEqual(path.name, "answer_key.jsonl")
                return original_digest(path)

            with patch.object(a, "digest", side_effect=check_access):
                with self.assertRaisesRegex(ValueError, "1 missing"):
                    a.load_observed(plan, frame, {model: [pred_path]})
            invalid = dict(predictions[0], raw="Unable to decide.", kind="invalid",
                           session="b0042", interface="Codex isolated respondent")
            write_lines(pred_path, [invalid, *predictions[1:]])
            parsed = a.load_observed(plan, frame, {model: [pred_path]})[1][model]
            self.assertEqual(parsed[invalid["request"]]["action"], "invalid")
            write_lines(pred_path, [dict(invalid, raw=""), *predictions[1:]])
            with self.assertRaisesRegex(ValueError, "without a returned terminal"):
                a.load_observed(plan, frame, {model: [pred_path]})
            write_lines(pred_path, predictions)
            a.score(
                SimpleNamespace(
                    plan=args.output,
                    log=[f"{model}={pred_path}"],
                    frame=frame,
                    output_dir=root / "analysis",
                )
            )
            report = json.loads((root / "analysis/results.json").read_text())
            self.assertEqual(report["donor_sensitivity"]["donors"], len({r["donor"] for r in donor_map}))
            stats = report["models"][model]
            previous = {
                r["case"]: r
                for r in csv.DictReader((original / "run/case_scores.csv").read_text().splitlines())
            }
            for short, arm in [("own", "own5"), ("matched", "matched5"), ("none", "none")]:
                expected = sum(previous[c][short + "_action"] == previous[c]["actual"] for c in keep)
                self.assertEqual(stats["arms"][arm]["correct"], expected)
            fixed = sum(
                previous[c]["own_action"] == previous[c]["actual"]
                and previous[c]["matched_action"] != previous[c]["actual"]
                for c in keep
            )
            self.assertEqual(stats["paired"]["own5_minus_matched5"]["fixed"], fixed)


if __name__ == "__main__":
    unittest.main()
