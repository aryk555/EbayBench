"""Create a case-level CSV and a self-contained, offline report after scoring."""
import csv
import html
import json
from pathlib import Path
from predict import ROOT
from score import records

D = ROOT / "data"
R = ROOT / "run"
COND = ("own", "matched", "none")
LABEL = {
    "own": "Own history",
    "matched": "Matched history",
    "none": "No history",
    "seller_reference": "Recorded seller action",
}


def dollar(p):
    return f"${p:,.2f}"


def pct(x):
    return "—" if x is None else f"{x:.1f}%"


def escape(x):
    return html.escape(str(x))


def illustration(rows, helped):
    """Post-score illustrations. Prefer both controls agreeing and close historical analogues."""
    choices = []
    for c in rows:
        actual = c["actual"]["action"]
        own = c["conditions"]["own"]["action"]
        others = [c["conditions"][x]["action"] for x in ("matched", "none")]
        if (own == actual) != helped or (others[0] == actual) == helped:
            continue
        t = c["target"]
        ratio = t["offer"] / t["ask"]
        near = sorted(c["history"]["own"], key=lambda r: abs(r["offer"] / r["ask"] - ratio))[:3]
        support = sum((r["action"] == own) for r in near)
        gap = min(abs(r["offer"] / r["ask"] - ratio) for r in near)
        choices.append((others[0] != others[1], -support, gap, c["case"], c))
    return min(choices)[-1] if choices else None


def main():
    stats = json.loads((R / "results.json").read_text())
    keys = {r["case"]: r for r in records(D / "answer_key.jsonl")}
    req = {r["request"]: r for r in records(D / "requests.jsonl")}
    pred = {r["request"]: r["prediction"] for r in records(R / "predictions.jsonl")}
    cases = {}
    for j in records(D / "assignments.jsonl"):
        rid, c, cond = j["request"], j["case"], j["condition"]
        if c not in cases:
            k = keys[c]
            cases[c] = dict(
                case=c,
                target=req[rid]["target"],
                actual={"action": k["action"], "counter_price": k["counter"]},
                conditions={},
                history={},
            )
        cases[c]["conditions"][cond] = pred[rid]
        cases[c]["history"][cond] = req[rid]["prior"]
    rows = [cases[c] for c in sorted(cases)]
    flat = []
    for c in rows:
        t = c["target"]
        k = keys[c["case"]]
        row = dict(
            case=c["case"],
            seller_id=k["seller"],
            listing_id=k["item"],
            thread_id=k["thread"],
            **t,
            history_n=len(c["history"]["own"]),
            actual=k["action"],
            actual_counter=k["counter"],
        )
        for cond in COND:
            p = c["conditions"][cond]
            row.update(
                {
                    cond + "_action": p["action"],
                    cond + "_counter": p["counter_price"],
                    cond + "_correct": p["action"] == k["action"],
                }
            )
        flat.append(row)
    with (R / "case_scores.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=flat[0].keys())
        out.writeheader()
        out.writerows(flat)
    examples = {
        label: c
        for label, c in [
            ("helped", illustration(rows, True)),
            ("misled", illustration(rows, False)),
        ]
        if c
    }
    (R / "illustrations.json").write_text(json.dumps(examples, indent=2) + "\n")
    m = stats["metrics"]
    d = stats["paired"]["matched"]
    n = stats["paired"]["none"]
    a = stats["actual"]
    titles = [
        "Condition",
        "Correct actions",
        "Gap to seller",
        "Actual accepts",
        "Actual declines",
        "Actual counters",
        "Median counter error¹",
        "Same counter cases²",
    ]
    table = []
    for cond in (*COND, "seller_reference"):
        z = m[cond]
        hits = z["by_action_correct"]
        vals = [
            LABEL[cond],
            f"{z['correct']}/{stats['offers']} ({pct(z['accuracy_pct'])})",
            f"{z['gap_to_seller_actions_pp']:.1f} pp",
        ] + [f"{hits[k]}/{a.get(k,0)}" for k in ("accept", "decline", "counter")]
        for key in ("correct_counters", "shared_counters"):
            x = z.get(key)
            vals.append(f"{pct(x['median_abs_price_error_pct_ask'])} (n={x['n']})" if x else "—")
        table.append(
            "<tr>"
            + "".join(f"<{tag}>{escape(v)}</{tag}>" for tag, v in zip(["th"] + ["td"] * 7, vals))
            + "</tr>"
        )

    def interval(comp):
        lo, hi = comp["bootstrap_95_pp"]
        return f"{comp['difference_pp']:+.1f} pp (95% interval {lo:+.1f} to {hi:+.1f})"

    options = "".join(
        f'<option value="{c["case"]}">{c["case"]} · {escape(c["target"]["category"])} · {dollar(c["target"]["offer"])} on {dollar(c["target"]["ask"])}</option>'
        for c in rows
    )
    picks = "".join(
        f'<button data-case="{c["case"]}">{("History helped" if k=="helped" else "History misled")} · {c["case"]}</button>'
        for k, c in examples.items()
    )
    cells = "".join(f'<th scope="col">{x}</th>' for x in titles)
    data = json.dumps({r["case"]: r for r in rows}, separators=(",", ":")).replace("<", "\\u003c")
    style = (Path(__file__).parent / "report.css").read_text()
    body = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>eBay seller benchmark · Astra pilot</title><style>{style}</style></head><body><h1>Can Astra predict this eBay seller?</h1>
    <p class="lead">With the seller’s own history, GPT-6.2 Astra predicted <strong>{m['own']['correct']} of {stats['offers']}</strong> actions correctly. It missed {m['own']['missed']} seller decisions, a gap of {m['own']['gap_to_seller_actions_pp']:.1f} percentage points. Its accuracy difference against matched history was <strong>{d['difference_pp']:+.1f} percentage points</strong>.</p>
    <p>{stats['offers']} real offers from {stats['sellers']} sellers · 297 fresh Astra contexts · 3 to 10 examples per history</p>
    <div class="wrap"><table><thead><tr>{cells}</tr></thead><tbody>{''.join(table)}</tbody></table></div>
    <p>The real sellers accepted {a.get("accept",0)} offers ({pct(100*a.get("accept",0)/len(rows))}), declined {a.get("decline",0)} ({pct(100*a.get("decline",0)/len(rows))}), and countered {a.get("counter",0)} ({pct(100*a.get("counter",0)/len(rows))}).</p>
    <p class="note">¹ On real counters that the model correctly identified, as a percentage of the asking price. ² Restricted to real counters where all three conditions predicted counter. Each action column shows correct predictions divided by the number of times sellers took that action. Replaying the recorded seller action is 100% by definition.</p>
    <h2>Paired differences</h2><p>The difference against matched history was <strong>{interval(d)}</strong>. Own history fixed {d['fixed']} and spoiled {d['spoiled']} predictions. The difference against no history was <strong>{interval(n)}</strong>. Own history fixed {n['fixed']} and spoiled {n['spoiled']} predictions. Intervals use 20,000 resamples of whole sellers.</p>
    <h2>Inspect a real offer</h2><p class="note">The buttons open illustrations selected after scoring. The selector includes every held-out offer.</p><div class="controls">{picks}</div><label for="sel">Offer</label><select id="sel">{options}</select><article id="card" class="casecard"></article>
    <h2>How the pilot was built</h2><p>Each seller contributed one held-out first offer on a separate listing. Past responses finished before January 1, 2013. Test listings started on or after that date. The comparison seller had the same number of earlier decisions in the same category, with asking prices between half and twice the target’s price. All amounts are USD.</p>
    <p>Sampling used the first 240,000 listing rows and 2,000,000 offer rows. Collectibles and sports memorabilia accounted for 62 of 99 offers. Results apply to this sample of repeat US sellers with stable asking prices and identifiable manual responses. A single model run per request leaves decoding variability unmeasured.</p>
    <p class="note">Backus, Blake, Larsen &amp; Tadelis (2020), <em>Sequential Bargaining in the Field</em>. <a href="https://www.nber.org/research/data/best-offer-sequential-bargaining">NBER public dataset</a>.</p>
    <script type="application/json" id="data">{data}</script>"""
    js = """<script>
    const data=JSON.parse(document.querySelector('#data').textContent),sel=document.querySelector('#sel');
    const money=n=>n.toLocaleString('en-US',{style:'currency',currency:'USD'});
    const action=x=>x.action+(x.action==='counter'?' '+money(x.counter_price):'');
    function draw(){
      const r=data[sel.value],t=r.target,card=document.querySelector('#card');card.replaceChildren();
      function append(parent,tag,text,cls){const node=document.createElement(tag);node.textContent=text;if(cls)node.className=cls;parent.append(node);return node}
      append(card,'h3',r.case+' · '+t.category);append(card,'p','The buyer offered '+money(t.offer)+' on an asking price of '+money(t.ask)+'. The seller chose '+action(r.actual)+'.','result');
      append(card,'p','Astra with own history: '+action(r.conditions.own)+'  |  Matched history: '+action(r.conditions.matched)+'  |  No history: '+action(r.conditions.none));
      const cols=append(card,'div','','split');
      for(const key of ['own','matched']){const col=append(cols,'div','');append(col,'strong',key==='own'?'Actual seller’s prior decisions':'Matched seller’s prior decisions');const ol=append(col,'ol','');for(const h of r.history[key])append(ol,'li',money(h.offer)+' on '+money(h.ask)+' → '+action({action:h.action,counter_price:h.counter}));}
    }
    sel.addEventListener('change',draw);document.querySelectorAll('[data-case]').forEach(b=>b.addEventListener('click',()=>{sel.value=b.dataset.case;draw()}));const first=document.querySelector('[data-case]');if(first)sel.value=first.dataset.case;draw();
    </script></body></html>"""
    (ROOT / "results.html").write_text(body + js)


if __name__ == "__main__":
    main()
