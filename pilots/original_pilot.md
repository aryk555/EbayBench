# Original Astra pilot

For the original 3–10-example pilot, open `results.html` in a browser to inspect the results and all 99 test cases offline. Each case shows the initial offer, the two sets of historical decisions, Astra’s three predictions and the real seller’s response. The complete analysis is in `run/results.json`, and `run/case_scores.csv` has one row per target.

## What was tested

One held-out first buyer offer per seller, paired across three conditions. The model predicted the manual seller action (accept, decline or counter) and the seller’s price if it predicted a counter. All amounts are USD. A profitable alternative action earns no credit for action matching.

Replaying the real seller’s recorded action scores 100% by definition. The gap to the human reference is the percentage of seller actions the model missed. A separate human forecaster was not tested.

The primary comparison is own-history accuracy minus matched-history accuracy on the same 99 offers. No history is the secondary comparison. Performance by action uses actual action counts as denominators. Counter-price errors are absolute dollar errors divided by the original asking price, multiplied by 100. The common-subset comparison uses identical true counters where all three conditions predicted counter.

## Source and sampling

Backus, Matthew, Thomas Blake, Bradley Larsen and Steven Tadelis (2020). “Sequential Bargaining in the Field: Evidence from Millions of Online Bargaining Interactions.” *Quarterly Journal of Economics* 135(3), 1319–1361. [Published paper](https://doi.org/10.1093/qje/qjaa003) · [NBER dataset page](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Authors’ download directory and codebook](https://back.nber.org/appendix/w24306/bargaining/).

1. For a bounded download, read the first 240,000 listing rows and the first 2,000,000 offer-event rows in published file order, plus one thread-file lookahead row. Join by anonymized item ID and verify the seller ID. Check seller-block contiguity within the offer prefix and discard the final seller block if it continues beyond the boundary. The ordered prefixes are a convenience frame. Held-out sellers are repeat US sellers in the joined frame.
2. Group by anonymized seller, listing and negotiation. Require exactly one initial buyer offer (`offr_type_id=0`), a consistent buyer and seller, and an unambiguous initial timestamp. In the codebook, a status describes the opposing party’s response. For a buyer opening, 1 is manual acceptance, 2 is manual decline, and 7 means countered. Codes 0 (expired), 6 (auto decline), 8 (another offer was accepted), and 9 (auto accept) are excluded. Unmapped codes are excluded. The codebook has no standalone withdrawal code. Only three identifiable manual statuses enter. Rejections are counted by first applicable reason.
3. The file rows within a negotiation can be unordered. For status 7, sort by creation time and require the unique immediate next event to be a seller counter (`offr_type_id=2`) from the same parties in the same negotiation. Its `offr_price` is the seller’s counter price and its creation time is when the counter was made. The initial record’s `response_time` sometimes differs from that event. For terminal accept/decline, require a single-row negotiation and parse `response_time` as a dated timestamp, as observed in the CSV. Exclude impossible or over-48-hour response times, invalid prices, offers above asking, and counter prices outside (buyer offer, asking price]. Require a stable listing asking price (`bin_rev=0`). This last field is used only to validate the historical asking price, never as a model feature.
4. Earlier decisions must have finished before January 1, 2013. Target listings must have started on or after that date. Omit observations falling between those definitions. Hash-rank eligible negotiations and retain one per listing. Reserve a disjoint development pool with a seeded seller-ID hash modulo five. Those sellers do not supply prompts or targets.
5. Order the remaining sellers and candidate targets by SHA-256 rank keyed to seed 24306. For each target, both history sets use distinct listings in its exact meta-category with asking prices between half and twice the target ask. Require 3–10 own-history examples. Select up to 10 of the most recently completed eligible decisions. Matched history comes from one different seller, with exactly the same number of examples. Among eligible donors, minimize the mean absolute log difference between the two sets of sorted historical asking prices. Break ties by seeded hash. The matcher uses prices, seller IDs, categories, timestamps and counts. It does not use target or historical actions to choose a match. Select the first eligible target per seller up to a cap of 100. This frame yielded 99.
6. Model-visible inputs are limited to category, asking price, opening offer and, for historical examples only, action and counter price. No identifiers, timing fields, later offers, sale prices, thresholds or condition names are in the prompt. Both history conditions use identical wording and chronological order. Condition order within each case came from a seeded shuffle. Each prediction used a new context. Agents were given the same fixed file-read/write wrapper and their own prompt only. Predictions were written before grading. The scripts keep joined identifiers for audit.

See `data/sample_flow.json` for the raw-row flow, joined-negotiation exclusions, split counts and history lengths. The eligible universe was 10,702 manual negotiations after cleaning. Of the 99 targets, 40 were collectibles and 22 were sports memorabilia/cards/fan-shop items. One seller contributed one target. This is an archival first-offer task with limited listing information and a single model generation per condition.

## Run settings

The executed model is hosted `gpt-6.2-astra`, run through fresh Codex subagents with low reasoning effort and `fork_turns=none`. The respondent instructions and the exact JSON shape are in `src/predict.py`. The session wrapper is in `run/settings.json`. Each respondent could use file tools to read its single prompt and write its answer. No web search or lookup was requested. Temperature, a generation seed and an immutable model snapshot were not exposed by this interface. The seed 24306 controls sampling and resampling; model responses may change on another run. The alternative API runner uses the same task text and low reasoning effort with schema-constrained JSON. An API rerun uses a different execution interface.

## Reproduce

Python 3.10+ and its standard library suffice. Run these commands from the extracted package directory.

```sh
# Verify the answer key and all histories using the bundled original row extracts.
python3 src/source_audit.py

# Re-score the frozen raw predictions without network access.
python3 src/score.py
python3 src/report.py

# Optional: reproduce data construction from the authors' two original gzip files.
python3 src/build.py /path/to/anon_bo_lists.csv.gz /path/to/anon_bo_threads.csv.gz

# Optional: create all blinded prompt files for independent fresh sessions.
python3 src/sessions.py prepare --workdir session_work

# After each session records its JSON as session_work/raw/pNNN.json, collect to a new file.
python3 src/sessions.py collect --workdir session_work --output run/replication.jsonl
python3 src/score.py --predictions run/replication.jsonl --output run/replication_results.json

# Alternatively, with your own authorized OpenAI API key set in the environment:
python3 src/predict.py --engine api --jobs 4 --output run/api_replication.jsonl
python3 src/score.py --predictions run/api_replication.jsonl --output run/api_replication_results.json
```

`run/astra_batch_input.jsonl` is ready for an OpenAI Responses Batch API replication. Each line is a separate blinded request. The `custom_id` is an opaque request ID used for scoring. The live API runner resumes a partial log by request ID. To start a fresh run, choose a new output filename. Do not inspect the answer key when generating predictions.

## Files

| File | Contents |
| --- | --- |
| `data/requests.jsonl` | 297 model inputs with opaque request IDs |
| `data/assignments.jsonl` | Request-to-case and condition mapping, reserved for scoring |
| `data/answer_key.jsonl` | Target actions, true counter prices, timestamps and upstream anonymized IDs |
| `data/history_links.jsonl`, `data/history_records.jsonl` | History provenance and chosen donor for every case |
| `data/sample_flow.json` | Eligibility, data partitions and exclusion audit |
| `run/predictions.jsonl` | Verbatim JSON strings, parsed predictions, logging timestamps, model and prompt hashes |
| `run/results.json`, `run/case_scores.csv` | Aggregate and case-level results |
| `run/illustrations.json` | Two examples selected after scoring where available |
| `run/settings.json`, `run/freeze.json` | Model settings and fingerprints of source prefixes and frozen inputs |
| `sources/selected_listings.csv`, `sources/selected_offer_rows.csv` | Original audit fields and 1-based data-record positions for every target and history negotiation |
| `sources/Codebook.xlsx` | Authors’ original variable and status definitions |
| `src/` | Sampling, prompt, inference, aggregation, scoring and report code |

The 95% paired intervals use 20,000 percentile bootstrap resamples of whole sellers with seed 24306. They describe uncertainty across the sampled seller population, conditional on these model draws. Historical examples and control donors may be reused across targets. The intervals do not account separately for dependence due to donor reuse or for model-generation variation.
