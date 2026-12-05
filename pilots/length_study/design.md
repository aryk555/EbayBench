# Three versus twenty prior seller decisions

This is the frozen 80-seller design. The checkpoint results in this release cover the first 20. The short and long histories share one cohort of 80 real first offers from 80 different sellers. The five scored conditions are own 3, matched 3, own 20, matched 20 and no history. Ground truth is the actual seller’s action and, where applicable, actual counter price. Replaying the recorded decisions gives the 100% reference.

## What changed

The original pilot had 99 targets with 3–10 earlier decisions. This extension requires 20 same-category, price-comparable, pre-cutoff decisions from both the real seller and one other seller. The same donor supplies both lengths. At each target, the most recent 3 of each 20-example history form the corresponding shorter prompt. All price, temporal, eligibility and privacy rules from the original pilot apply.

To find eligible sellers, the extension joins the first 800,000 listing rows and first 4,800,000 offer rows, with one additional offer row to check the final seller boundary. The sampler tries original-pilot sellers first, prioritizing their exact previous target. It then searches other sellers in the original seeded order. The 100-case cap yielded 80 sellers. The enriched cohort includes 22 original targets and 58 new targets. All matching and selection used the predeclared eligibility rules and pre-offer features. The number of previous examples, sample size, inputs and request fingerprints were fixed before inspecting model scores.

The full design contains 400 planned entries. Twenty-two no-history prompts matched original targets and inputs byte-for-byte and were eligible for reuse. In the 20-seller head-to-head, all 100 entries per model are complete. The broader experiment was paused at the user's request. Partial predictions are supplied for resumption.

## Scoring and uncertainty

The main seller-specific comparison at each length is own minus matched action accuracy. The within-seller history-length comparison is own 20 minus own 3. The report also gives own minus no history for both lengths, matched 20 minus matched 3, and the change in own-minus-matched advantage. Each comparison is paired on the same offers. The 95% intervals are 20,000 percentile bootstrap resamples of whole sellers, seed 24306. A fix is a correct reference-condition prediction where the comparator was wrong. A spoil is the reverse. The counts of fixes and spoils refer to the first-listed condition relative to the second.

Price error equals the absolute difference between predicted and actual counter price, divided by asking price. The conditional metric uses real counters on which each condition predicted counter. For each length, the common subset contains real counters where own, matched and no history all chose counter. The JSON also reports the stricter subset shared by all five conditions. Small denominators should be read along with their estimates.

## Reproduce from the package root

```sh
# Audit the larger candidate frame’s selected original rows.
python3 src/source_audit.py --length-study

# Optionally rebuild the cohort from the two public archives.
python3 src/build.py /path/to/anon_bo_lists.csv.gz /path/to/anon_bo_threads.csv.gz --ids-out run/target_ids.json
python3 src/build.py /path/to/anon_bo_lists.csv.gz /path/to/anon_bo_threads.csv.gz --output length_study/data --length-study --list-rows 800000 --thread-rows 4800000 --preferred-ids run/target_ids.json --ids-out length_study/run/target_ids.json

# Print the neutral, isolated session files for a rerun. This stage uses no answer key.
python3 src/length_sessions.py prepare --workdir session_work

# Or run all 400 independently through an authorized OpenAI API account.
python3 src/predict.py --engine api --requests length_study/data/requests.jsonl --output length_study/run/api_replication.jsonl
python3 src/score.py --sample length_study/data --predictions length_study/run/api_replication.jsonl --output length_study/run/api_replication_results.json
```

`data/` contains blinded requests, ground truth, anonymized case identifiers, history provenance, and exclusion counts. `run/` contains settings and checksums, the record of newly dispatched and carried-forward responses, raw predictions, case scores, summary metrics and post-score illustrations. `sources/` contains the selected original event and listing fields for auditing. The authors’ codebook and full source citation are in the parent package.
