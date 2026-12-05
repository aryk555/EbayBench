"""Create the offline comparison report for the paired 3/20 experiment."""
from pathlib import Path
import csv
import html
import json
from predict import ROOT
from score import records
from report import illustration

BASE = ROOT / "length_study"
RUN = BASE / "run"
ARMS = {
    "own3": "Own history · 3",
    "matched3": "Matched history · 3",
    "own20": "Own history · 20",
    "matched20": "Matched history · 20",
    "none": "No history",
    "seller_reference": "Recorded seller action",
}


def npercent(n):
    return "—" if n is None else f"{n:.1f}%"


def price_info(m, field):
    v = m[field]
    return f"{npercent(v['median_abs_price_error_pct_ask'])} (n={v['n']})"


def as_table(head, rows):
    h = "".join(f'<th scope="col">{html.escape(str(x))}</th>' for x in head)
    body = "".join(
        "<tr>"
        + "".join(
            f"<{tag}>{html.escape(str(v))}</{tag}>"
            for v, tag in zip(row, ["th"] + ["td"] * (len(row) - 1))
        )
        + "</tr>"
        for row in rows
    )
    return (
        '<div class="wrap"><table><thead><tr>'
        + h
        + "</tr></thead><tbody>"
        + body
        + "</tbody></table></div>"
    )


def interval(x):
    lo, hi = x["bootstrap_95_pp"]
    return f"{x['difference_pp']:+.1f} pp ({lo:+.1f} to {hi:+.1f})"


def main():
    stats = json.loads((RUN / "results.json").read_text())
    old = json.loads((ROOT / "run/results.json").read_text())
    req = {r["request"]: r for r in records(BASE / "data/requests.jsonl")}
    predictions = {r["request"]: r["prediction"] for r in records(RUN / "predictions.jsonl")}
    keys = {r["case"]: r for r in records(BASE / "data/answer_key.jsonl")}
    cases = {}
    for a in records(BASE / "data/assignments.jsonl"):
        c, cond, rid = a["case"], a["condition"], a["request"]
        if c not in cases:
            k = keys[c]
            cases[c] = dict(
                case=c,
                target=req[rid]["target"],
                actual=dict(action=k["action"], counter_price=k["counter"]),
                conditions={},
                history={},
            )
        cases[c]["conditions"][cond] = predictions[rid]
        if cond in ("own20", "matched20"):
            cases[c]["history"][cond] = req[rid]["prior"]
    flat = []
    for cid in sorted(cases):
        c = cases[cid]
        k = keys[cid]
        actual = c["actual"]
        row = dict(
            case=cid,
            seller_id=k["seller"],
            listing_id=k["item"],
            thread_id=k["thread"],
            **c["target"],
            actual=actual["action"],
            actual_counter=actual["counter_price"],
        )
        for cond, ans in c["conditions"].items():
            row.update(
                {
                    cond + "_action": ans["action"],
                    cond + "_counter": ans["counter_price"],
                    cond + "_correct": ans["action"] == actual["action"],
                }
            )
        flat.append(row)
    with (RUN / "case_scores.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=flat[0].keys())
        writer.writeheader()
        writer.writerows(flat)
    view = [
        dict(
            **{k: c[k] for k in ("case", "target", "actual")},
            conditions={
                "own": c["conditions"]["own20"],
                "matched": c["conditions"]["matched20"],
                "none": c["conditions"]["none"],
            },
            history={"own": c["history"]["own20"], "matched": c["history"]["matched20"]},
        )
        for c in cases.values()
    ]
    picks = {
        k: cases[c["case"]]
        for k, c in [("helped", illustration(view, True)), ("misled", illustration(view, False))]
        if c
    }
    (RUN / "illustrations.json").write_text(json.dumps(picks, indent=2) + "\n")
    m = stats["metrics"]
    d = stats["paired"]
    a = stats["actual"]
    n = stats["offers"]
    rows = []
    for arm, label in ARMS.items():
        x = m[arm]
        rows.append(
            [
                label,
                f"{x['correct']}/{n} ({x['accuracy_pct']:.1f}%)",
                f"{x['gap_to_seller_actions_pp']:.1f} pp",
                *[
                    f"{x['by_action_correct'][k]}/{a.get(k,0)}"
                    for k in ("accept", "decline", "counter")
                ],
                price_info(x, "correct_counters"),
            ]
        )
    t = as_table(
        [
            "Astra condition or reference",
            "Actions matched",
            "Gap to seller",
            "Actual accepts",
            "Actual declines",
            "Actual counters",
            "Median counter error¹",
        ],
        rows,
    )
    cs = [
        ("own3_minus_matched3", "Own minus matched · 3 examples"),
        ("own20_minus_matched20", "Own minus matched · 20 examples"),
        ("own3_minus_none", "Own 3 minus no history"),
        ("own20_minus_none", "Own 20 minus no history"),
        ("own20_minus_own3", "Own 20 minus own 3"),
        ("matched20_minus_matched3", "Matched 20 minus matched 3"),
    ]
    pairs = as_table(
        ["Paired comparison", "Difference (95% interval)", "Fixed", "Spoiled"],
        [[label, interval(d[k]), d[k]["fixed"], d[k]["spoiled"]] for k, label in cs],
    )
    cp = []
    for length in (3, 20):
        cols = [
            m[k][f"shared_{length}_counters"] for k in (f"own{length}", f"matched{length}", "none")
        ]
        cp.append(
            [length, cols[0]["n"], *[npercent(x["median_abs_price_error_pct_ask"]) for x in cols]]
        )
    prices = as_table(
        ["History length", "Common true counters", "Own history", "Matched history", "No history"],
        cp,
    )
    om = old["metrics"]
    op = old["paired"]
    original = as_table(
        ["Original 99-offer pilot", "Accuracy", "Gap to seller"],
        [
            [
                label,
                f"{om[arm]['correct']}/99 ({om[arm]['accuracy_pct']:.1f}%)",
                f"{om[arm]['gap_to_seller_actions_pp']:.1f} pp",
            ]
            for arm, label in [
                ("own", "Own history · 3–10"),
                ("matched", "Matched history · 3–10"),
                ("none", "No history"),
                ("seller_reference", "Recorded seller action"),
            ]
        ],
    )
    options = "".join(
        f'<option value="{c}">{c} · {html.escape(cases[c]["target"]["category"])} · ${cases[c]["target"]["offer"]:,.2f} on ${cases[c]["target"]["ask"]:,.2f}</option>'
        for c in sorted(cases)
    )
    buttons = "".join(
        f'<button data-case="{c["case"]}">{("History helped" if k=="helped" else "History misled")} · {c["case"]}</button>'
        for k, c in picks.items()
    )
    payload = json.dumps(cases, separators=(",", ":")).replace("<", "\\u003c")
    style = (Path(__file__).parent / "report.css").read_text()
    lead = d["own20_minus_own3"]
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>eBay seller benchmark · 3 vs 20</title><style>{style} details{{margin:20px 0}} summary{{cursor:pointer;font-weight:600}} .recent{{font-weight:700}} .controls{{margin-bottom:12px}}</style></head>
    <body><h1>Can Astra predict this seller?</h1><p class="lead">With 20 of the seller’s prior decisions, GPT-6.2 Astra matched <strong>{m['own20']['correct']} of {n}</strong> real responses. It missed {m['own20']['missed']} actions, a <strong>{m['own20']['gap_to_seller_actions_pp']:.1f}-point gap</strong> to the sellers’ recorded decisions.</p>
    <p>On these same offers, the difference between 20 and 3 examples from the real seller was <strong>{interval(lead)}</strong>. With 20 examples, the own-history advantage over matched history was <strong>{interval(d['own20_minus_matched20'])}</strong>.</p>
    {t}<p class="note">The sellers accepted {a.get('accept',0)} ({100*a.get('accept',0)/n:.1f}%), declined {a.get('decline',0)} ({100*a.get('decline',0)/n:.1f}%), and countered {a.get('counter',0)} ({100*a.get('counter',0)/n:.1f}%). ¹ Median absolute counter-price error as a percentage of asking price, conditional on correctly predicting a counter. Replaying each seller’s recorded action is 100% by definition.</p>
    <h2>What changed on the same offers?</h2>{pairs}<p class="note">Fixed and spoiled count individual offers whose correctness changed. All intervals use 20,000 paired resamples of whole sellers. The change in own-minus-matched advantage from 3 to 20 examples was {interval(stats['change_in_personalization_lift'])}.</p>
    <h2>Compare counter prices on the same cases</h2>{prices}<p class="note">Each row includes real counters where own, matched and no-history Astra all chose counter. Errors are percentages of the original asking price.</p>
    <h2>Inspect a real offer</h2><p>The two buttons show illustrations selected after scoring. The selector includes every test offer. Within each history, the final 3 decisions are the exact examples in the shorter prompt.</p>
    <div class="controls">{buttons}</div><label for="sel">Held-out offer</label><select id="sel">{options}</select><article id="card" class="casecard"></article>
    <h2>The original 99-offer pilot</h2><p>Before the fixed-length test, Astra predicted 99 other case entries with 3–10 examples per history. Twenty-two targets appear in both studies. Each study is scored on its own cases. The original own-minus-matched difference was {interval(op['matched'])}.</p>{original}
    <h2>How the length test worked</h2><p>The first 800,000 listing rows and 4.8 million offer rows yielded 80 repeat US sellers who qualified, one target per seller. The 3- and 20-example conditions use exactly the same target, true seller and donor. The shorter context is the most recent 3 of the 20 decisions. Histories are in the target’s exact category and within a factor of two of its asking price. All historical decisions finished before January 1, 2013. Test listings started on or after that date.</p>
    <p>The 80 offers generated 400 condition scores. Twenty-two no-history responses were carried forward for the identical original targets, leaving 378 new Astra sessions. The sample includes 30 collectibles and 22 sports memorabilia offers. Results describe this historical sample and one draw per prompt.</p>
    <p class="note">Backus, Blake, Larsen &amp; Tadelis (2020), <em>Sequential Bargaining in the Field</em>. <a href="https://www.nber.org/research/data/best-offer-sequential-bargaining">NBER public dataset</a>.</p>
    <script id="data" type="application/json">{payload}</script>"""
    js = """<script>
    const all=JSON.parse(document.querySelector('#data').textContent),sel=document.querySelector('#sel');
    const money=n=>n.toLocaleString('en-US',{style:'currency',currency:'USD'});
    const outcome=r=>r.action+(r.action==='counter'?' '+money(r.counter_price):'');
    function add(parent,tag,text,cls){const el=document.createElement(tag);el.textContent=text;if(cls)el.className=cls;parent.append(el);return el}
    function render(){const c=all[sel.value],t=c.target,card=document.querySelector('#card');card.replaceChildren();
      add(card,'h3',c.case+' · '+t.category);add(card,'p','The buyer offered '+money(t.offer)+' on '+money(t.ask)+'. The seller chose '+outcome(c.actual)+'.','result');
      for(const size of [3,20])add(card,'p',size+' examples — own seller: '+outcome(c.conditions['own'+size])+' | matched seller: '+outcome(c.conditions['matched'+size]));
      add(card,'p','No history: '+outcome(c.conditions.none));const cols=add(card,'div','','split');
      for(const key of ['own20','matched20']){const col=add(cols,'div','');add(col,'strong',key==='own20'?'Real seller’s decisions':'Matched seller’s decisions');const ol=add(col,'ol','');c.history[key].forEach((h,i)=>add(ol,'li',money(h.offer)+' on '+money(h.ask)+' → '+outcome({action:h.action,counter_price:h.counter}),i>=17?'recent':''));}}
    sel.addEventListener('change',render);document.querySelectorAll('[data-case]').forEach(b=>b.addEventListener('click',()=>{sel.value=b.dataset.case;render()}));const first=document.querySelector('[data-case]');if(first)sel.value=first.dataset.case;render();
    </script></body></html>"""
    (BASE / "results.html").write_text(page + js)


if __name__ == "__main__":
    main()
