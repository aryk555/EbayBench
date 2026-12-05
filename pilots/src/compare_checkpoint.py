"""Pair the two complete 20-seller logs, check identities and compute seller-level uncertainty."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
import random
import statistics
from predict import ROOT, validate
from score import records, quantile

ASTRA = ROOT / "length_study/checkpoint_20"
LUNA = ROOT / "model_comparison/luna/checkpoint_20"
OUT = ROOT / "model_comparison"
ARMS = ["none", "own3", "matched3", "own20", "matched20"]
NAMES = ["gpt-6.2-astra", "gpt-5.6-luna"]
SEED = 24306

def interval(values,indices):
    samples=sorted(100*sum(values[i] for i in sample)/len(sample) for sample in indices)
    return {"difference_pp":100*sum(values)/len(values),
            "bootstrap_95_pp":[quantile(samples,.025),quantile(samples,.975)]}

def main():
    stats={}; predictions={}
    for model,folder in zip(NAMES,[ASTRA,LUNA]):
        stats[model]=json.loads((folder/"results.json").read_text())
        log=folder/"predictions.jsonl"
        assert stats[model]["model"]==model and stats[model]["predictions_sha256"]==sha256(log.read_bytes()).hexdigest()
        preds=records(log)
        assert len(preds)==len({r["request"] for r in preds})==100 and {r["model"] for r in preds}=={model}
        predictions[model]={r["request"]:validate(r["raw"]) for r in preds}
    for f in ("requests.jsonl","assignments.jsonl","answer_key.jsonl"):
        assert (ASTRA/"data"/f).read_bytes()==(LUNA/"data"/f).read_bytes()
    keys={r["case"]:r for r in records(ASTRA/"data/answer_key.jsonl")}
    cases=sorted(keys); assert len(cases)==len({r["seller"] for r in keys.values()})==20
    mapping=defaultdict(dict)
    for r in records(ASTRA/"data/assignments.jsonl"):mapping[r["case"]][r["condition"]]=r["request"]
    rows=[];hits={}
    for model,by_request in predictions.items():
        hits[model]={}
        for arm in ARMS:
            hits[model][arm]=[]
            for case in cases:
                key=keys[case];rid=mapping[case][arm];pred=by_request[rid]
                correct=int(pred["action"]==key["action"])
                hits[model][arm].append(correct)
                rows.append(dict(case=case,seller=key["seller"],model=model,condition=arm,request=rid,
                                 ask=key["ask"],offer=key["offer"],actual=key["action"],actual_counter=key["counter"],
                                 predicted=pred["action"],predicted_counter=pred["counter_price"],correct=correct))
        for length in (3,20):
            hits[model][f"own_minus_matched_{length}"]=[a-b for a,b in zip(hits[model][f"own{length}"],hits[model][f"matched{length}"])]
    with (OUT/"checkpoint_case_scores.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    rng=random.Random(SEED); inds=[rng.choices(range(len(cases)),k=len(cases)) for _ in range(20000)]
    diffs={}
    for metric in hits[NAMES[0]]:
        paired=[a-b for a,b in zip(hits[NAMES[0]][metric],hits[NAMES[1]][metric])]
        diffs[metric]=interval(paired,inds)
        if metric in ARMS:diffs[metric].update(astra_only_right=paired.count(1),luna_only_right=paired.count(-1))
    result=dict(offers=20,sellers=20,models=stats,astra_minus_luna=diffs,
                sample="first 20 of 80 frozen case IDs",actual=stats[NAMES[0]]["actual"],
                seed=SEED,bootstrap_draws=20000,scored_predictions=len(rows))
    (OUT/"checkpoint_results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("Verified 20 sellers × 5 conditions × 2 models.")
    for m in NAMES:print(m,{arm:stats[m]["metrics"][arm]["correct"] for arm in ARMS})
    print("Astra minus Luna",diffs["own20"],"seller-specific advantage",diffs["own_minus_matched_20"])

if __name__=="__main__":
    main()
