# Scoring the five-example benchmark

`benchmark/analysis.py` scores one locked cohort at a time. It uses Python 3.10+ and NumPy. Run commands from the repository root. No API credentials or upstream downloads are necessary for grading.

## Seal before inference

```sh
python3 benchmark/analysis.py freeze \
  --frame runs/deadline/frame --scope checkpoint \
  --models gpt-6.2-astra gpt-5.6-luna --output runs/deadline/scoring-plan.json
```

The model IDs in this example must match the actual tested model IDs. Use `--scope full` for the registered six-model, 2,000-seller design. For a prespecified smaller readout, supply a text file with one case ID per line through `--cases`. Choose that case list from the blind frame before generation and include all selected offers from every chosen seller. Archive the immutable plan and time of creation. A seal fingerprints the inputs, assignments, answer key and donor mapping when available and lists model IDs, selected cases and statistical settings. Freezing the answer key uses only its file hash.

## Grade a complete readout

```sh
python3 benchmark/analysis.py score \
  --frame runs/deadline/frame --plan runs/deadline/scoring-plan.json \
  --log gpt-6.2-astra=runs/deadline/astra/predictions.jsonl \
  --log gpt-5.6-luna=runs/deadline/luna/predictions.jsonl \
  --output-dir runs/deadline/scored
```

Multiple disjoint shards may use the same model ID. The scorer verifies the exact texts and hashes, unique terminal replies, frozen arm assignments, nesting and matched pair completeness before opening the outcomes for grading. It rejects a missing reply or duplicate selected request. It treats a terminal provider response with invalid output as a wrong prediction, retains the failure count and leaves price undefined. Transport errors require recovery by the runner. Checkpoint output describes only the common prespecified set for which all the listed models have finished. The output directory must be new. Generated files are `report.md`, `results.json` and `case_scores.csv`.

## Estimands and denominators

- The primary outcome is the paired difference in action accuracy between own five and matched five. Compare own five with no history separately. Precision in counter pricing cannot turn a wrong action into a correct one.
- The complete full design reports frame-weighted action accuracy using the provided stratum expansion weight per seller. Each of 2,000 sellers contributes three distinct targets. An estimate in percentage points is 100 times the weighted mean of paired correctness differences. Raw counts and unweighted accuracies remain available. For deadline checkpoints, all weights are one and the report describes the actual cohort without extrapolation to the archival seller population.
- Resample complete sellers with replacement within each stratum. All paired predictions and all of a seller’s offers move together. The implementation draws the count of each unique within-seller contrast sum from the stratum’s multinomial distribution. This is algebraically the ordinary stratified empirical cluster bootstrap for each reported contrast. The default percentile intervals use 20,000 draws and seed 24306. A stratum with one seller contributes no measurable between-seller uncertainty. The procedure conditions on the frozen donors and the single observed model generation for each prompt.
- The primary model defaults to GPT-6.2 Astra. Pointwise intervals accompany each estimate. For the secondary family of five-example seller-specific effects in the other models, the machine-readable results include Bonferroni familywise 95% intervals. Five-example cross-model gain contrasts form a separate adjusted family (15 pairs if six models were run). The additional endpoints are descriptive. Report whether the primary interval clears zero and the preregistered 3-point practical threshold.
- The historical seller action is the answer key. The gap to the human record equals 100% minus model accuracy. It is distinct from the performance of an independent human forecaster. Report per-action recall out of the observed accepts, declines and counters; a zero denominator means unmeasurable.
- A fix is a case where the first condition was right and the comparator wrong; a spoil is the reverse. Both are unweighted counts. Counter-price error equals 100 × |predicted counter − actual counter| / asking price. Report unweighted medians and means among real counters identified by that arm. The shared subsets are the same real counters identified by all three conditions at that length; the JSON also contains strict five-condition overlap and shared offers across models at own five and own twenty.
- When the frozen frame includes donor provenance, a sensitivity analysis removes all targets from every test seller exposed to one comparison seller at a time. The report gives the range of the resulting five-example accuracy gains, retaining the original stratum shares. This directly checks dependence on a single donor. It is descriptive.
- Twenty-example arms exist only in the long-history stratum. The history-length contrasts and difference in the real-minus-similar gain at 20 versus 5 use only the same deep offers with nested histories and the same control seller. The two illustrative cases, when available, are chosen in stable case-ID order after grading. Each shows where own history fixed or spoiled the comparison, the nearest historical offer fraction in each history and all model predictions. A history example is contextual evidence rather than a model-explanation claim.

Run `python3 -m unittest discover -s benchmark/tests -p 'test_analysis.py'` to check whole-seller weighted resampling, completeness-before-grading and agreement with the original Astra scores on the 13 archived sellers for whom exactly five examples were used.

## Live Astra and Luna checkpoints

From the repository root run `python3 benchmark/watch_deadline.py --spool /path/to/isolated-sessions --commit` in a Python environment with NumPy, ReportLab, pypdf, pypdfium2 and Pillow. The spool contains the blind prompt cards and per-model session replies prepared by `benchmark/isolated.py`. Omit `--commit` for a local readout without Git commits. Every 20 seconds the collector updates `runs/deadline/collection_status.json` when counts change and writes an independent heartbeat in the spool. Git captures status and model output every two minutes. The collector records native terminal responses directly. A nonempty returned refusal or malformed reply counts as wrong. An absent output is still outstanding.

The nested 20- and 115-seller reports appear in `runs/deadline/stage20_results` and `runs/deadline/bounded115_results` only after both models have returned every request in the respective preselected cohort. Each includes its own immutable raw log snapshots, two-page PDF, standalone accuracy graph and detailed numerical output. A completed 20-seller checkpoint is part of the 115-seller cohort. Their results cannot be treated as independent replications.
