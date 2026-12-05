# Can an AI learn how this seller negotiates?

A buyer offers $20 for a collectible listed at $34.99. Would its seller accept, decline or name a different price? In one real test case, a seller who had previously declined exactly that offer on another $34.99 listing accepted this time. Astra predicted decline after seeing the seller's history. This is one of two illustrations selected after scoring, and it shows why a model that knows someone's past can still get an individual decision wrong.

## What the experiment buys us

Every model gets the same target three times in separate conversations. One prompt gives five decisions by the actual seller. Another gives five decisions by one different seller who negotiated in the same category and asking-price range. We choose that seller using earlier asking prices and offer-to-ask ratios. The third prompt gives no history. The two sets of examples look identical to the model. Comparing real with similar history measures how much it matters **whose** examples the system sees. Comparing real with no history includes the benefit of simply seeing how negotiations work in this market.

The answer is the seller's actual manual response to the first buyer offer. Exact action agreement earns one point. Counter prices receive a separate error measured as a percentage of the asking price. We count a malformed model reply as wrong, keep it in the denominator, and separately report output completion. The confidence intervals resample whole sellers because each seller supplies three targets. Model inputs exclude identifiers, outcomes, subsequent offers, automatic thresholds and response times.

## How to describe the evidence

In the first completed five-example checkpoint, the four models each answered all 180 prompts on the same 60 offers from 20 sellers. Astra matched 48 human actions with the real seller versus 36 with a similar seller. Luna matched 50 versus 36. All four point estimates favored real history. Of the 60 sellers' decisions, 49 were acceptances and only three were declines. The sample leaves substantial uncertainty about individual action types and between-model differences. DeepSeek and Qwen often used their 1,024-token allowance before returning an answer, especially without examples. The report separates strict accuracy from analyses of answers both conditions completed. Codex and Modal have different generation controls.

A second post-scoring illustration makes the potential benefit tangible. A buyer offered $15 on a $29.99 sports collectible. This seller had accepted all five earlier offers, including $20 on $39.99. The comparable seller had countered $10 on $20 with $12. Astra predicted accept with the real history, counter at $20 with the comparable history, and counter at $25 with no history. The seller accepted. See cases `e4ef4d275f367b2aa5` and `e566ee94c1c9503af7` in the [objective case scores](../runs/deadline/stage20_four_models_results/case_scores.csv).

## Why researchers might care

**Revenue.** A seller assistant that reliably predicts a merchant's next move could draft acceptable replies for review. This benchmark measures agreement and counter-price error. It cannot estimate realized revenue, since buyers never saw the model's alternative actions. A subsequent opt-in A/B test could measure completed sales, net revenue and seller overrides.

**Consumer AI safety and alignment.** A false acceptance has a different consequence from an overly aggressive counter. Report action-specific errors, particularly how often a model would accept an offer a seller declined. A predicted past preference grants no authority to transact. A prospective evaluation could measure how well a system knows when to ask a seller before making a commitment.

**Related work.** BehaviorBench already predicts individual actions from real financial histories. PersonalLLM evaluates individual preference adaptation using simulated users. SovereignNegotiation-Bench studies agents' fidelity to a principal's instructions in controlled bargaining. EbayBench contributes historical, bilateral commerce decisions, real counter prices and a same-target comparison against another seller with similar earlier offers. Researchers can test whether the value of identifying the right seller survives stricter matching, multiple alternate donors and new time periods. [BehaviorBench](https://arxiv.org/abs/2606.02798) · [PersonalLLM](https://proceedings.iclr.cc/paper_files/paper/2025/file/a730abbcd6cf4a371ca9545db5922442-Paper-Conference.pdf) · [SovereignNegotiation-Bench](https://arxiv.org/abs/2607.02814)

## Assessment after the first four-model comparison

| Question | Assessment | Reason |
|---|---:|---|
| Is the methodology sound? | 7/10 | Chronology, blinded paired controls, an observed human answer and a deterministic grader are strengths. Listing differences, donor selection, output failures and different inference interfaces limit interpretation. |
| Is the design novel? | 6/10 | Individual action prediction from behavioral history already exists. The specific contribution is a controlled seller swap with a concrete real-world action and price. |
| Is it important? | 8/10 | Delegated commerce makes errors tangible, and completed negotiations supply ground truth at scale. Whether delegation increases seller welfare remains open. |
| Is it pitchable? | 9/10 | One real offer, three prompts and the human response explain the experiment in under a minute. |
| Are these results meaningful? | 6/10 | The four estimates point in the same direction, but share the same 20 sellers. Output truncation and the small number of declines limit claims about model quality. |

## Updated assessment on 345 offers

I would raise the meaningfulness of the seller-history result to **8/10**. The completed DeepSeek, Qwen and Kimi runs each have 1,035 valid predictions, and each model's 95% seller-level interval for real versus similar history is above zero. They share the same 115 sellers, so these are three measurements on one population. The assessment for an intelligence ranking is **3/10**. With only 20 declines, rare actions still have little precision. The accepted offers make up 264 of 345 responses. Action mix, provider settings and the selected repeat-seller sample matter when interpreting comparisons. See the [345-offer grades](../runs/format-repair/results/direct/modal_only_deadline_results/report.md).

For researchers, the most defensible pitch is a counterfactual about the prompt: **swap only whose past decisions an assistant sees, and measure how often it predicts the same person's next real choice.** It tests a component of behavioral alignment. The existing data do not record sellers' contemporaneous utility or permission to delegate. A prospective revenue study would measure net proceeds and overrides. A consumer-safety study would measure unwanted acceptances and whether asking for confirmation reduces them.

## What the larger design tests

The audited data currently support 345 offers from 115 sellers plus 2,934 offers from 978 entirely different sellers. Of the latter, 201 offers support both five and twenty examples. Three new conditions are unnecessary for that comparison: reuse the no-history prediction and add one real and one similar twenty-example history. The registered target beyond these cohorts is 2,000 new sellers, 6,000 distinct offers and 500 sellers in a nested twenty-example comparison. At six models that design uses 126,000 predictions. Sample size, funded provider access and completion are recorded separately.

The three primary questions are how much the correct seller's history helps, whether longer histories increase that benefit on the same offers, and whether the size of the benefit differs across models. Keep histories, prompts and target IDs fixed across models. Record provider generation controls, first terminal returns, invalid outputs and missing responses. Report seller-clustered uncertainty, per-action recall and both the common subset and denominators for counter-price error. Before interpreting a ranking as a capability difference, compare models under a common output budget and examine how often each produced a valid answer. A public historical dataset also leaves training exposure uncertain.

## Reproduce and judge

From a fresh checkout, install `benchmark/report-requirements.txt` and run `python benchmark/readouts.py` to verify source receipts and grade completed cohorts offline. The audit checks request hashes and replays the raw provider envelopes. To rerun inference, see the [hosted runner](../benchmark/hosted.md). For independent task-level scoring, see the [Valkyrie verifier](../benchmark/valk_grade.md). Judges can inspect the [two-page report](../runs/deadline/stage20_four_models_results/report.pdf), [graph](../runs/deadline/stage20_four_models_results/accuracy.png), [captioned demonstration](demo-stage20.mp4), [frozen identifiers and answer key](../runs/deadline/frame/) and [original data and codebook](https://www.nber.org/research/data/best-offer-sequential-bargaining).
