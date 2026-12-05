"""Freeze a scoring plan, then score paired model responses to held-out eBay offers."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "pilots" / "src"))
from predict import prompt, validate

ACTIONS = ("accept", "decline", "counter")
BASE = ("none", "matched5", "own5")
LONG = ("matched20", "own20")
ARMS = BASE + LONG
FRAME_FILES = ("requests.jsonl", "assignments.jsonl", "answer_key.jsonl")
PROTOCOL = "ebaybench-5-20/scoring-v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def lines(path):
    with Path(path).open() as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def digest(path):
    with Path(path).open("rb") as handle:
        return sha256_stream(handle)


def sha256_stream(handle):
    result = sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        result.update(chunk)
    return result.hexdigest()


def index(path, field):
    result = {}
    for row in lines(path):
        key = row[field]
        require(key not in result, f"Duplicate {field} in {path.name}: {key}")
        result[key] = row
    return result


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def read_assignments(frame):
    assignments = index(frame / "assignments.jsonl", "request")
    by_case = defaultdict(dict)
    for rid, row in assignments.items():
        case, arm = row["case"], row["condition"]
        require(arm in ARMS and arm not in by_case[case], f"Invalid or repeated arm: {case}/{arm}")
        by_case[case][arm] = rid
    for case, arms in by_case.items():
        require(set(arms) in (set(BASE), set(ARMS)), f"Incomplete frame design for {case}")
    return assignments, by_case


def freeze(args):
    assignments, by_case = read_assignments(args.frame)
    models = args.models
    require(models and len(models) == len(set(models)), "Provide unique model IDs.")
    cases = set(by_case)
    if args.cases:
        entries = [x.strip() for x in args.cases.read_text().splitlines() if x.strip()]
        require(len(entries) == len(set(entries)), "Duplicate case in checkpoint selection.")
        cases = set(entries)
    require(cases and cases <= set(by_case), "Empty or unknown case selection.")
    selected = sorted(rid for c in cases for rid in by_case[c].values())
    if args.scope == "full":
        require(
            len(models) == 6
            and len(cases) == 6000
            and len(selected) == 21000
            and len(selected) == len(assignments),
            "Full design requires 6 models and all 21,000 requests.",
        )
    plan = dict(
        protocol=PROTOCOL,
        scope=args.scope,
        primary_model=args.primary_model,
        models=models,
        case_ids=sorted(cases),
        requests_per_model=len(selected),
        frame_sha256={f: digest(args.frame / f) for f in FRAME_FILES},
        bootstrap_draws=args.draws,
        bootstrap_seed=args.seed,
        invalid_policy="A returned terminal reply with invalid JSON/schema scores wrong. Missing replies block grading.",
    )
    history_map = args.frame / "history_links.jsonl"
    if history_map.exists():
        plan["frame_sha256"][history_map.name] = digest(history_map)
    require(args.draws >= 2000, "Use at least 2,000 seller bootstrap draws.")
    if args.output.exists():
        require(
            json.loads(args.output.read_text()) == plan,
            "Existing sealed plan differs. Choose a new path.",
        )
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as f:
            f.write(json.dumps(plan, indent=2) + "\n")
    print(f"Frozen {len(cases)} cases × {len(models)} model(s), {len(selected):,} requests per model.")


def load_observed(plan, frame, logs):
    """Validate all blinded predictions before opening the case outcomes."""
    require(set(logs) == set(plan["models"]), "Log model IDs differ from the sealed plan.")
    for f in FRAME_FILES[:2]:
        require(digest(frame / f) == plan["frame_sha256"][f], f"Frozen {f} changed.")
    assignments, by_case = read_assignments(frame)
    prompts = index(frame / "requests.jsonl", "request")
    require(assignments.keys() == prompts.keys(), "Inputs and assignments differ.")
    ids = sorted(plan["case_ids"])
    chosen = {rid for c in ids for rid in by_case[c].values()}
    require(len(chosen) == plan["requests_per_model"], "Case list differs from the sealed plan.")
    hashes = {}
    for c in ids:
        arms = by_case[c]
        target = prompts[arms["none"]]["target"]
        for arm, rid in arms.items():
            job = prompts[rid]
            length = 0 if arm == "none" else 20 if arm in LONG else 5
            require(
                job["target"] == target and len(job["prior"]) == length,
                f"Prompt design mismatch: {c}/{arm}",
            )
            hashes[rid] = sha256(prompt(job).encode()).hexdigest()
        if "own20" in arms:
            for who in ("own", "matched"):
                require(
                    prompts[arms[who + "20"]]["prior"][-5:] == prompts[arms[who + "5"]]["prior"],
                    f"Histories are not nested: {c}/{who}",
                )
    parsed = {}
    fingerprints = {}
    for model, paths in logs.items():
        result = {}
        fingerprints[model] = []
        for path in paths:
            file_hash = sha256()
            # Fingerprint exactly the bytes being graded even if an append-only live log grows later.
            with path.open("rb") as f:
                for line in f:
                    file_hash.update(line)
                    if not line.strip():
                        continue
                    r = json.loads(line)
                    require(r.get("model") == model, f"Unexpected model in {path.name}")
                    rid = r["request"]
                    require(rid in assignments, f"Unknown request {rid} in {path.name}")
                    if rid not in chosen:
                        continue
                    require(rid not in result, f"Duplicate terminal prediction: {model}/{rid}")
                    require(
                        r.get("prompt_sha256") == hashes[rid], f"Prompt hash mismatch: {model}/{rid}"
                    )
                    # HTTP endpoints and hosted Codex sessions provide different evidence
                    # that the provider actually returned a terminal response.
                    if r.get("kind") == "invalid":
                        is_http = isinstance(r.get("provider_body"), str) and 200 <= r.get("http", 0) < 300
                        is_isolated = (
                            r.get("interface") == "Codex isolated respondent"
                            and isinstance(r.get("session"), str)
                            and r["session"].startswith("b") and r["session"][1:].isdigit()
                            and isinstance(r.get("raw"), str) and bool(r["raw"].strip())
                            and r.get("error") is None
                        )
                        require(
                            is_http or is_isolated,
                            f"Invalid row without a returned terminal reply: {model}/{rid}",
                        )
                        if is_isolated:
                            try:
                                validate(r["raw"])
                            except (ValueError, TypeError):
                                pass
                            else:
                                raise ValueError(f"Valid isolated reply mislabeled invalid: {model}/{rid}")
                        result[rid] = {"action": "invalid", "counter_price": None}
                        continue
                    require(
                        isinstance(r.get("raw"), str)
                        and r.get("error") is None
                        and r.get("kind") in (None, "valid"),
                        f"Missing terminal model reply: {model}/{rid}",
                    )
                    try:
                        result[rid] = validate(r["raw"])
                    except (ValueError, TypeError):
                        result[rid] = {"action": "invalid", "counter_price": None}
            fingerprints[model].append({"file": path.name, "sha256": file_hash.hexdigest()})
        missing = chosen - result.keys()
        require(
            not missing,
            f"{model} has {len(result)}/{len(chosen)} selected replies; {len(missing)} missing.",
        )
        parsed[model] = result
    require(
        digest(frame / FRAME_FILES[2]) == plan["frame_sha256"][FRAME_FILES[2]],
        "Frozen answer key changed.",
    )
    all_keys = index(frame / FRAME_FILES[2], "case")
    require(set(by_case) == all_keys.keys(), "Case IDs differ from the answer key.")
    keys = [all_keys[c] for c in ids]
    chosen_sellers = {k["seller"] for k in keys}
    partial_dispatch = plan["scope"] == "checkpoint" and "schedule_sha256" in plan
    if partial_dispatch:
        schedule = frame.parent/"isolated_schedule.jsonl"
        require(digest(schedule) == plan["schedule_sha256"], "Dispatch order changed.")
        prefix = {r["request"] for r in list(lines(schedule))[:750]}
        require(set(ids) == {c for c, arms in by_case.items() if set(arms.values()) <= prefix},
                "Timed checkpoint differs from its frozen 750-slot rule.")
    require(
        partial_dispatch or set(ids) == {c for c, k in all_keys.items() if k["seller"] in chosen_sellers},
        "Checkpoint cuts a seller cluster. Include all of each selected seller's cases.",
    )
    strata = defaultdict(set)
    seller_counts = Counter()
    seller_strata = {}
    for k in keys:
        c, seller, stratum = k["case"], k["seller"], k["stratum"]
        target = prompts[by_case[c]["none"]]["target"]
        require(
            k["action"] in ACTIONS
            and all(k[x] == target[x] for x in ("category", "ask", "offer"))
            and math.isfinite(k["ask"])
            and k["ask"] > 0,
            f"Invalid target record: {c}",
        )
        require(
            k["action"] != "counter"
            or (
                isinstance(k["counter"], (int, float))
                and math.isfinite(k["counter"])
                and k["counter"] > 0
            ),
            f"Invalid recorded counter: {c}",
        )
        require(
            stratum in ("deep", "standard") and (stratum == "deep") == ("own20" in by_case[c]),
            f"Stratum/condition mismatch: {c}",
        )
        w = float(k["weight"])
        require(math.isfinite(w) and w > 0, f"Invalid inclusion weight: {c}")
        strata[stratum].add(w)
        require(seller_strata.setdefault(seller, stratum) == stratum, "Seller crosses strata.")
        seller_counts[seller] += 1
    require(all(len(v) == 1 for v in strata.values()), "Expected a common expansion weight per stratum.")
    if plan["scope"] == "full":
        require(
            set(seller_counts.values()) == {3}
            and Counter(seller_strata.values()) == {"standard": 1500, "deep": 500},
            "The full scoring frame has unexpected seller counts.",
        )
    require(
        len(set(seller_counts.values())) == 1 or (plan["scope"] == "checkpoint" and
            "schedule_sha256" in plan and max(seller_counts.values()) <= 3),
        "Each seller in the scored cohort must have the same number of targets.",
    )
    return keys, parsed, by_case, prompts, fingerprints


def pct(num, den):
    return 100.0 * float(num) / float(den) if den else None


def price_summary(errors, mask):
    vals = errors[mask]
    return {
        "n": int(len(vals)),
        "median_abs_pct_ask": float(np.median(vals)) if len(vals) else None,
        "mean_abs_pct_ask": float(vals.mean()) if len(vals) else None,
    }


def weighted_accuracy(hit, weights, mask):
    return pct(weights[mask & hit].sum(), weights[mask].sum())


def summarize(observed, predicted, hit, errors, weights, included, masks):
    n = int(included.sum())
    if not n:
        return None
    right = int((hit & included).sum())
    recalls = {}
    for action in ACTIONS:
        actual = (observed == action) & included
        recalls[action] = dict(
            correct=int((hit & actual).sum()),
            total=int(actual.sum()),
            accuracy_pct=pct((hit & actual).sum(), actual.sum()),
            weighted_accuracy_pct=weighted_accuracy(hit, weights, actual),
        )
    return dict(
        correct=right,
        total=n,
        raw_accuracy_pct=pct(right, n),
        accuracy_pct=weighted_accuracy(hit, weights, included),
        gap_to_recorded_actions_pp=100 - weighted_accuracy(hit, weights, included),
        invalid=int(((predicted == "invalid") & included).sum()),
        by_actual_action=recalls,
        predicted_counts=dict(Counter(predicted[included].tolist())),
        counter_prices={k: price_summary(errors, m) for k, m in masks.items()},
    )


class SellerBootstrap:
    """Draw from the empirical distribution of within-seller sums in each stratum."""

    def __init__(self, keys, weights, draws, seed):
        self.draws = draws
        self.seed = seed
        self.strata = {}
        for name in sorted({k["stratum"] for k in keys}):
            indices = np.asarray([i for i, k in enumerate(keys) if k["stratum"] == name])
            sellers = [keys[i]["seller"] for i in indices]
            _, inverse = np.unique(sellers, return_inverse=True)
            self.strata[name] = indices, inverse, float(weights[indices[0]])

    def estimate(self, values, included, adjusted_tests=1):
        # Sample whole sellers. A partial-dispatch checkpoint can give sellers
        # different numbers of completed targets, so its sampled denominator varies.
        rng = np.random.default_rng(self.seed)
        boot = np.zeros(self.draws)
        bootstrap_denominator = np.zeros(self.draws)
        total = 0.0
        numerator = 0.0
        n_sellers = 0
        for indices, groups, unit_weight in self.strata.values():
            subset = included[indices]
            if not subset.any():
                continue
            require(subset.all(), "The contrast must include whole strata.")
            sums = np.bincount(groups, weights=values[indices]).astype(int)
            sizes = np.bincount(groups)
            if np.all(sizes == sizes[0]):
                support, freq = np.unique(sums, return_counts=True)
                boot += unit_weight * (
                    rng.multinomial(len(sums), freq / freq.sum(), size=self.draws) @ support
                )
                bootstrap_denominator += unit_weight * len(indices)
            else:
                support, freq = np.unique(np.column_stack((sums, sizes)), axis=0, return_counts=True)
                sample = rng.multinomial(len(sums), freq / freq.sum(), size=self.draws) @ support
                boot += unit_weight * sample[:, 0]
                bootstrap_denominator += unit_weight * sample[:, 1]
            numerator += unit_weight * sums.sum()
            total += unit_weight * len(indices)
            n_sellers += len(sums)
        if not total:
            return None
        out = dict(difference_pp=pct(numerator, total), offers=int(included.sum()), sellers=n_sellers)
        estimates = boot * 100 / bootstrap_denominator
        out["bootstrap_95_pp"] = np.quantile(estimates, [0.025, 0.975]).tolist()
        if adjusted_tests > 1:
            alpha = 0.05 / adjusted_tests
            out["familywise_95_bonferroni_pp"] = np.quantile(
                estimates, [alpha / 2, 1 - alpha / 2]
            ).tolist()
            out["comparisons_in_family"] = adjusted_tests
        return out


def illustrations(keys, model, arm_ids, prompts, parsed):
    results = []
    pres = parsed[model]
    # Prefer one fix and one spoil, then fill with genuine available illustrations.
    selected = set()
    for sign, kind in (
        (1, "helped"), (-1, "misled"), (1, "helped"), (-1, "misled"),
        (0, "left correctness unchanged"), (0, "left correctness unchanged"),
    ):
        if len(results) == 2:
            break
        for k in keys:
            if k["case"] in selected:
                continue
            arms = arm_ids[k["case"]]
            forecasts = {a: pres[r] for a, r in arms.items()}
            own = forecasts["own5"]["action"] == k["action"]
            similar = forecasts["matched5"]["action"] == k["action"]
            if int(own) - int(similar) != sign:
                continue
            evidence = {}
            for a in ("own5", "matched5"):
                past = prompts[arms[a]]["prior"]
                nearest = min(past, key=lambda r: abs(r["offer"] / r["ask"] - k["offer"] / k["ask"]))
                evidence[a] = {
                    "action_counts": dict(Counter(x["action"] for x in past)),
                    "nearest_historical_offer_fraction": nearest,
                }
            results.append(
                dict(
                    kind=kind,
                    model=model,
                    case=k["case"],
                    target={x: k[x] for x in ("category", "ask", "offer")},
                    actual={x: k[x] for x in ("action", "counter")},
                    predictions=forecasts,
                    history=evidence,
                )
            )
            selected.add(k["case"])
            break
    return results


def grade(plan, keys, parsed, arm_ids, prompts):
    observed = np.array([k["action"] for k in keys])
    ask = np.asarray([k["ask"] for k in keys])
    actual_price = np.asarray([k["counter"] if k["action"] == "counter" else np.nan for k in keys])
    deep = np.array([k["stratum"] == "deep" for k in keys])
    all_cases = np.ones(len(keys), dtype=bool)
    weights = np.asarray([float(k["weight"]) if plan["scope"] == "full" else 1.0 for k in keys])
    basis = (
        "inverse sampling weights by seller stratum"
        if plan["scope"] == "full"
        else "observed checkpoint offers, equal weights"
    )
    sampler = SellerBootstrap(keys, weights, plan["bootstrap_draws"], plan["bootstrap_seed"])
    summary = dict(
        protocol=PROTOCOL,
        scope=plan["scope"],
        accuracy_weighting=basis,
        offers=len(keys),
        sellers=len({k["seller"] for k in keys}),
        actual_counts=dict(Counter(observed.tolist())),
        actual_weighted_pct={a: pct(weights[observed == a].sum(), weights.sum()) for a in ACTIONS},
        strata={
            s: {
                "offers": sum(k["stratum"] == s for k in keys),
                "sellers": len({k["seller"] for k in keys if k["stratum"] == s}),
            }
            for s in sorted({k["stratum"] for k in keys})
        },
        bootstrap_draws=plan["bootstrap_draws"],
        bootstrap_seed=plan["bootstrap_seed"],
        primary_model=plan["primary_model"],
        models={},
        cross_model=[],
        shared_across_models={},
    )
    per_case = []
    hit_by_model = {}
    counter_by_model = {}
    error_by_model = {}
    for model in plan["models"]:
        answers = parsed[model]
        pred = {}
        hit = {}
        counter = {}
        errors = {}
        for arm in ARMS:
            rows = [
                answers[arm_ids[k["case"]][arm]] if arm in arm_ids[k["case"]] else None for k in keys
            ]
            arr = np.array([r["action"] if r else "" for r in rows])
            prices = np.asarray(
                [r["counter_price"] if r and r["action"] == "counter" else np.nan for r in rows]
            )
            pred[arm] = arr
            hit[arm] = arr == observed
            counter[arm] = (arr == "counter") & (observed == "counter")
            errors[arm] = np.abs(prices - actual_price) * 100 / ask
            for k, r in zip(keys, rows):
                if r:
                    per_case.append(
                        dict(
                            case=k["case"],
                            seller=k["seller"],
                            stratum=k["stratum"],
                            model=model,
                            condition=arm,
                            request=arm_ids[k["case"]][arm],
                            category=k["category"],
                            ask=k["ask"],
                            offer=k["offer"],
                            actual=k["action"],
                            actual_counter=k.get("counter"),
                            predicted=r["action"],
                            predicted_counter=r["counter_price"],
                            correct=int(r["action"] == k["action"]),
                        )
                    )
        shared5 = counter["none"] & counter["own5"] & counter["matched5"]
        shared20 = counter["none"] & counter["own20"] & counter["matched20"] & deep
        metrics = {}
        for arm in ARMS:
            masks = {"conditional": counter[arm]}
            if arm in BASE:
                masks["shared_5"] = shared5
            if arm in (*LONG, "none"):
                masks["shared_20"] = shared20
            masks["shared_all_5_conditions"] = shared5 & shared20
            value = summarize(
                observed,
                pred[arm],
                hit[arm],
                errors[arm],
                weights,
                deep if arm in LONG else all_cases,
                masks,
            )
            if value:
                metrics[arm] = value
        paired = {}
        for left, right in (
            ("own5", "matched5"),
            ("own5", "none"),
            ("own20", "matched20"),
            ("own20", "none"),
            ("own20", "own5"),
            ("matched20", "matched5"),
        ):
            subset = deep if left in LONG or right in LONG else all_cases
            d = hit[left].astype(int) - hit[right].astype(int)
            adjust = 1
            if (left, right) == ("own5", "matched5") and model != plan["primary_model"]:
                adjust = len(set(plan["models"]) - {plan["primary_model"]})
            result = sampler.estimate(d, subset, adjust)
            if result:
                result.update(
                    fixed=int(((d == 1) & subset).sum()),
                    spoiled=int(((d == -1) & subset).sum()),
                    unchanged_correctness=int(((d == 0) & subset).sum()),
                )
                paired[f"{left}_minus_{right}"] = result
        own_gain = hit["own5"].astype(int) - hit["matched5"].astype(int)
        gain20 = hit["own20"].astype(int) - hit["matched20"].astype(int)
        if deep.any():
            paired["change_in_seller_specific_gain_20_minus_5"] = sampler.estimate(
                gain20 - own_gain, deep
            )
        hit_by_model[model] = dict(
            own5=hit["own5"].astype(int), gain5=own_gain, own20=hit["own20"].astype(int), gain20=gain20
        )
        counter_by_model[model] = counter
        error_by_model[model] = errors
        summary["models"][model] = dict(arms=metrics, paired=paired)
    pairs = list(combinations(plan["models"], 2))
    for left, right in pairs:
        for metric in ("own5", "gain5", "own20", "gain20"):
            mask = deep if metric.endswith("20") else all_cases
            d = hit_by_model[left][metric] - hit_by_model[right][metric]
            result = sampler.estimate(d, mask, len(pairs) if metric == "gain5" else 1)
            if result:
                summary["cross_model"].append(dict(left=left, right=right, metric=metric, **result))
    for arm in ("own5", "own20"):
        common = np.logical_and.reduce([counter_by_model[m][arm] for m in plan["models"]])
        summary["shared_across_models"][arm] = {
            m: price_summary(error_by_model[m][arm], common) for m in plan["models"]
        }
    illustrative_model = (
        plan["primary_model"] if plan["primary_model"] in plan["models"] else plan["models"][0]
    )
    summary["illustrations_selected_after_scoring"] = illustrations(
        keys, illustrative_model, arm_ids, prompts, parsed
    )
    return summary, per_case


def donor_sensitivity(keys, case_scores, links, full):
    """Drop complete test sellers exposed to each donor, retaining original stratum mix."""
    seller_keys = {k["case"]: k["seller"] for k in keys}
    stratum = {k["seller"]: k["stratum"] for k in keys}
    group_sellers = defaultdict(set)
    for seller, group in stratum.items():
        group_sellers[group].add(seller)
    donor_sellers = defaultdict(set)
    use = Counter()
    for case, seller in seller_keys.items():
        donor = links[case]["donor"]
        require(donor != seller, f"Target and donor coincide for {case}")
        donor_sellers[donor].add(seller)
        use[donor] += 1
    mass = Counter()
    for k in keys:
        mass[k["stratum"]] += float(k["weight"]) if full else 1.0
    total_mass = sum(mass.values())
    seller_sum = defaultdict(Counter)
    seller_targets = Counter(seller_keys.values())
    for row in case_scores:
        if row["condition"] == "own5":
            seller_sum[row["model"]][row["seller"]] += row["correct"]
        elif row["condition"] == "matched5":
            seller_sum[row["model"]][row["seller"]] -= row["correct"]
    estimates = {}
    for model, totals in seller_sum.items():
        means = {seller: totals[seller] / n for seller, n in seller_targets.items()}
        group_totals = {
            g: sum(means[seller] for seller in sellers) for g, sellers in group_sellers.items()
        }
        leave_out = []
        for affected in donor_sellers.values():
            if any(sellers <= affected for sellers in group_sellers.values()):
                continue
            value = 0.0
            for group, sellers in group_sellers.items():
                removed = affected & sellers
                remaining = (group_totals[group] - sum(means[s] for s in removed)) / (
                    len(sellers) - len(removed)
                )
                value += remaining * mass[group] / total_mass
            leave_out.append(100 * value)
        estimates[model] = dict(
            valid_deletions=len(leave_out),
            min_gain_pp=min(leave_out, default=None),
            max_gain_pp=max(leave_out, default=None),
        )
    return dict(
        donors=len(donor_sellers),
        largest_targets_per_donor=max(use.values()),
        largest_target_sellers_per_donor=max(len(x) for x in donor_sellers.values()),
        own5_minus_matched5_leave_one_donor_out=estimates,
    )


def display_number(x, digits=1):
    return "—" if x is None else f"{x:.{digits}f}"


def as_interval(row):
    lo, hi = row["bootstrap_95_pp"]
    return f"{row['difference_pp']:+.1f} pp ({lo:+.1f} to {hi:+.1f})"


def describe_prediction(r, pricekey="counter_price"):
    return r["action"] + (f" at ${r[pricekey]:,.2f}" if r["action"] == "counter" else "")


def markdown(summary):
    models = summary["models"]
    focal = summary["primary_model"] if summary["primary_model"] in models else next(iter(models))
    top = models[focal]["arms"]["own5"]
    main = models[focal]["paired"]["own5_minus_matched5"]
    nohist = models[focal]["paired"]["own5_minus_none"]
    scope = "Full benchmark" if summary["scope"] == "full" else "Sealed checkpoint"
    text = [
        f"# EbayBench · {scope}",
        "",
        f"With five decisions from the real seller, **{focal} matched {top['accuracy_pct']:.1f}% of actions**. "
        f"The real seller’s examples changed accuracy by **{as_interval(main)}** against a similar seller "
        f"and by **{as_interval(nohist)}** against no history.",
        "",
        f"The comparison uses {summary['offers']:,} distinct offers from {summary['sellers']:,} sellers. "
        f"The accuracy calculation uses {summary['accuracy_weighting']}. "
        "Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.",
    ]
    lo, hi = main["bootstrap_95_pp"]
    if lo > 3:
        interpretation = (
            "The entire primary interval is above the preregistered three-point practical threshold."
        )
    elif hi < 0:
        interpretation = (
            "The entire primary interval is below zero. This cohort favors the similar seller’s history."
        )
    elif lo > 0:
        interpretation = "The interval supports a positive seller-specific gain. Its lower bound is below or equal to the three-point practical threshold."
    elif hi < 3:
        interpretation = "The interval includes zero and places its upper bound below the three-point practical threshold."
    else:
        interpretation = "The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved."
    text.extend(["", interpretation])
    if summary["scope"] == "checkpoint":
        text.extend(
            [
                "",
                "Every selected offer-condition pair has a terminal response from each listed model. "
                "These estimates describe only this checkpoint.",
            ]
        )
    text.extend(
        [
            "",
            "## Action and price accuracy",
            "",
            "| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for model, value in models.items():
        for arm, row in value["arms"].items():
            counts = [
                f"{row['by_actual_action'][a]['correct']}/{row['by_actual_action'][a]['total']}"
                for a in ACTIONS
            ]
            p = row["counter_prices"]["conditional"]
            err = f"{display_number(p['median_abs_pct_ask'])}% ({p['n']})" if p["n"] else "— (0)"
            text.append(
                f"| {model} | {arm} | {row['correct']}/{row['total']} | {row['accuracy_pct']:.1f}% | "
                f"{row['gap_to_recorded_actions_pp']:.1f} pp | " + " | ".join(counts) + f" | {err} |"
            )
    actual = summary["actual_counts"]
    text.extend(
        [
            "",
            "The sellers accepted "
            + str(actual.get("accept", 0))
            + " offers, declined "
            + str(actual.get("decline", 0))
            + " and countered "
            + str(actual.get("counter", 0))
            + ". The three action columns show the unweighted number right divided by the number of real examples of each action. "
            "A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.",
            "",
            "## Within-model comparisons",
            "",
            "| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for model, value in models.items():
        for name, row in value["paired"].items():
            text.append(
                f"| {model} | {name.replace('_minus_', ' − ').replace('_',' ')} | {as_interval(row)} "
                f"| {row.get('fixed','—')} | {row.get('spoiled','—')} |"
            )
    text.extend(
        [
            "",
            "Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. "
            "The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.",
            "",
            "## Comparing models on the same offers",
            "",
        ]
    )
    if summary["cross_model"]:
        text.extend(
            [
                "| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |",
                "|---|---|---:|---:|",
            ]
        )
        for row in summary["cross_model"]:
            if row["metric"] == "gain5":
                lo, hi = row.get("familywise_95_bonferroni_pp", row["bootstrap_95_pp"])
                text.append(
                    f"| {row['left']} | {row['right']} | {as_interval(row)} | {lo:+.1f} to {hi:+.1f} pp |"
                )
    else:
        text.append("One model was scored in this sealed cohort.")
    text.extend(
        [
            "",
            "## Counter prices on identical offers",
            "",
            "| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for model, value in models.items():
        for length in (5, 20):
            arms = value["arms"]
            if f"own{length}" not in arms:
                continue
            shared = [
                arms[a]["counter_prices"][f"shared_{length}"]
                for a in (f"own{length}", f"matched{length}", "none")
            ]
            med = ["—" if x["n"] == 0 else f"{x['median_abs_pct_ask']:.1f}%" for x in shared]
            text.append(f"| {model} | {length} | {shared[0]['n']} | " + " | ".join(med) + " |")
    text.extend(
        [
            "",
            "Errors above are unweighted median absolute price errors as a percentage of asking price. "
            "Each row uses only the true counters identified by all three named conditions. "
            "Small denominators make the medians unstable.",
            "",
            "## Two real offers selected after scoring",
            "",
        ]
    )
    if not summary["illustrations_selected_after_scoring"]:
        text.append(
            "There were no cases where changing the history source changed whether the example model was right."
        )
    for ex in summary["illustrations_selected_after_scoring"]:
        target = ex["target"]
        text.append(
            f"**History {ex['kind']} · {ex['case']}.** A buyer offered ${target['offer']:,.2f} on a "
            f"${target['ask']:,.2f} listing in {target['category']}."
        )
        detail = []
        for arm, label in (("own5", "real"), ("matched5", "similar")):
            near = ex["history"][arm]["nearest_historical_offer_fraction"]
            detail.append(
                f"In the {label} seller’s history, the nearest offer as a share of ask was "
                f"${near['offer']:,.2f} on ${near['ask']:,.2f}. The seller chose {describe_prediction(near,'counter')}."
            )
        forecasts = ex["predictions"]
        detail.append(
            f"{ex['model']} predicted {describe_prediction(forecasts['own5'])} with the real history, "
            f"{describe_prediction(forecasts['matched5'])} with the similar history and "
            f"{describe_prediction(forecasts['none'])} with none. The actual reply was {describe_prediction(ex['actual'],'counter')}."
        )
        text.extend([" ".join(detail), ""])
    if "donor_sensitivity" in summary:
        d = summary["donor_sensitivity"]
        v = d["own5_minus_matched5_leave_one_donor_out"][focal]
        text.extend(
            [
                "## Comparison-seller reuse",
                "",
                f"The cohort draws on {d['donors']} comparison sellers. The most reused donor supplies "
                f"{d['largest_targets_per_donor']} targets.",
            ]
        )
        if v["valid_deletions"]:
            text.append(
                f"Removing all test sellers exposed to one donor at a time gave "
                f"{focal} real-minus-similar gains from {v['min_gain_pp']:+.1f} to "
                f"{v['max_gain_pp']:+.1f} points. This is a sensitivity range, with the original stratum shares held fixed."
            )
        text.append("")
    text.extend(
        [
            "## Interpretation",
            "",
            "A positive real-minus-similar difference means the seller’s own historical decisions helped on average. "
            "The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. "
            "They do not cover another round of model randomness, alternative donors or public-data contamination. "
            "Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.",
        ]
    )
    return "\n".join(text) + "\n"


def score(args):
    plan = json.loads(args.plan.read_text())
    require(plan.get("protocol") == PROTOCOL, "Unsupported scoring plan.")
    logs = defaultdict(list)
    for spec in args.log:
        model, sep, path = spec.partition("=")
        require(sep and path, "Each --log must be MODEL=/path/to/predictions.jsonl.")
        logs[model].append(Path(path))
    keys, parsed, arm_ids, prompts, fingerprints = load_observed(plan, args.frame, logs)
    out = Path(args.output_dir)
    require(not out.exists(), "Output already exists. Use a new run directory.")
    summary, rows = grade(plan, keys, parsed, arm_ids, prompts)
    history_name = "history_links.jsonl"
    if history_name in plan["frame_sha256"]:
        history_path = args.frame / history_name
        require(
            digest(history_path) == plan["frame_sha256"][history_name], "Frozen donor mapping changed."
        )
        summary["donor_sensitivity"] = donor_sensitivity(
            keys, rows, index(history_path, "case"), plan["scope"] == "full"
        )
    summary["scoring_plan_sha256"] = digest(args.plan)
    summary["log_fingerprints"] = fingerprints
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        dest = Path(tmp) / out.name
        dest.mkdir()
        write_json(dest / "results.json", summary)
        (dest / "report.md").write_text(markdown(summary))
        with (dest / "case_scores.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        dest.rename(out)
    print(f"Scored {len(rows):,} predictions on {len(keys):,} offers. Report: {out/'report.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    create = sub.add_parser(
        "freeze", help="Define models and cohort before inference (no model evaluation)."
    )
    create.add_argument("--frame", type=Path, required=True)
    create.add_argument("--models", nargs="+", required=True)
    create.add_argument("--scope", choices=["full", "checkpoint"], required=True)
    create.add_argument(
        "--cases", type=Path, help="One outcome-blind case ID per line, selecting whole sellers."
    )
    create.add_argument("--primary-model", default="gpt-6.2-astra")
    create.add_argument("--draws", type=int, default=20000)
    create.add_argument("--seed", type=int, default=24306)
    create.add_argument("--output", type=Path, required=True)
    create.set_defaults(func=freeze)
    grade_ap = sub.add_parser(
        "score", help="Validate complete sealed observations and generate reports."
    )
    grade_ap.add_argument("--frame", type=Path, required=True)
    grade_ap.add_argument("--plan", type=Path, required=True)
    grade_ap.add_argument(
        "--log",
        action="append",
        required=True,
        help="Repeat MODEL=path for each model or disjoint log shard.",
    )
    grade_ap.add_argument("--output-dir", type=Path, required=True)
    grade_ap.set_defaults(func=score)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
