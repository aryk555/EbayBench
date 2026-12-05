# Predicting individual eBay sellers

Open **report.pdf** for the two-page research brief and chart. Open **results.html** for the original Astra pilot and its offline explorer. The head-to-head covers 20 sellers, 100 predictions per model across five conditions, and 200 scored entries. All figures come from hosted calls on real negotiation records.

## Two completed comparisons

1. **Original Astra pilot.** GPT-6.2 Astra on 99 sellers (one offer per seller), with own, similar or no history. Histories supplied 3–10 examples. See `original_pilot.md`, `run/` and `data/`.
2. **Astra and GPT-5.6 Luna on the same 20 sellers.** First 20 case IDs of the pre-existing 80-seller frame. The cutoff was chosen for the hackathon deadline before inspecting these five-condition scores. It prioritizes an initial block of the original sampling order, which favored repeat sellers from the first pilot. The two models saw identical inputs. Each model had 0, 3 or 20 earlier examples. Both history conditions shared the same category, asking-price band, example count and ordering rule. With 3 examples, the model saw the last 3 decisions of the same 20. No history is a single condition shared across lengths. These 20 sellers accepted 15, countered 5 and declined none.

The two models' complete logs, answer keys and summaries for the 20 sellers are in `length_study/checkpoint_20/` (Astra) and `model_comparison/luna/checkpoint_20/`. The paired model comparison is in `model_comparison/checkpoint_results.json`. A flat file with every scored prediction is `model_comparison/checkpoint_case_scores.csv`. For action recall and counter-price errors, including the shared-counter subsets, inspect each model’s `results.json`. Conditional price error is expressed as a percent of asking price. Empty action denominators are unmeasurable. All intervals resample whole sellers 20,000 times and describe individual contrasts.

## Reproduce the scores offline

Requires Python 3.10 or newer, standard library only. Run from this folder.

```sh
python3 src/source_audit.py
python3 src/source_audit.py --length-study
python3 src/score.py --output run/recomputed.json
python3 src/score.py --sample length_study/checkpoint_20/data --predictions length_study/checkpoint_20/predictions.jsonl --output length_study/checkpoint_20/results.json
python3 src/score.py --sample model_comparison/luna/checkpoint_20/data --predictions model_comparison/luna/checkpoint_20/predictions.jsonl --output model_comparison/luna/checkpoint_20/results.json
python3 src/compare_checkpoint.py
```

To run another hosted model, `src/predict.py` accepts `--requests length_study/checkpoint_20/data/requests.jsonl`, `--model MODEL_ID` and a new `--output`. Its API mode expects a compatible OpenAI Responses endpoint and an authorized key. Different providers may require different API parameters. The actual Astra and Luna runs used low-effort Codex respondents, with a fresh context for each offer-condition, and no disclosed temperature or immutable model version. Blinded texts are produced by `src/predict.py:prompt`. Offer IDs, times, thresholds, seller IDs and later outcomes are excluded from these texts. The collector validates every log's prompt hash before grading. Fixed seeds reproduce sampling and scoring. Model outputs can vary.

## Sampling and auditing

Read `original_pilot.md` and `length_study/design.md` for status-code interpretation, selections and how to reproduce the larger frozen frame from the upstream archives. Seed 24306 controls sampling. The first study used 240,000 listings and 2 million offer rows. The larger frame used 800,000 listings and 4.8 million offer rows. These ordered prefixes favor some seller types. `data/sample_flow.json` and `length_study/data/sample_flow.json` account for raw rows and negotiation exclusions by reason, including the loss from joining bounded file prefixes. The sample includes only identifiable manual first-offer decisions. Full original downloads are excluded. The supplied small source extracts and codebook support auditing.

## Paused work

The larger Astra run recorded 236 of 378 additional calls and can reuse 22 identical no-history entries, including calls counted in the completed 20-seller analysis. The other 60 sellers are outside the head-to-head. Raw in-progress output and status are in `partial/`; the two schedules map opaque filenames to requests. GPT-5.5 was rejected by the hosted interface before inference. 5 GPT-6 Sol predictions were recorded before the user prioritized Luna. Neither is graded here. No responses were imputed.

[Original eBay research data](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Download directory](https://back.nber.org/appendix/w24306/bargaining/)

The later research design is in `full_trial/plan.pdf`. The proposed primary uses five examples and a nested 20-example test. `full_trial/available_frame.json` records the measured eligibility at each length. Recompute it with `python3 full_trial/census.py LISTINGS.gz THREADS.gz --output frame.json` for the same 800,000 and 4.8 million prefixes. The first two Qwen web predictions are in `partial/qwen_raw.jsonl`; Qwen has no completed comparison.
