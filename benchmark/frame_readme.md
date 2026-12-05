# Seller frame construction

`frame.py` builds two disjoint sets of real offers. The development set measures throughput and supports model-independent engineering checks. The test set supplies the scored offers. Each prediction uses one independent context. Pass only the formatted content from `requests.jsonl` to a model. The opaque request ID is for the caller’s log.

## Sources and eligibility

Use the authors’ [original codebook and gzip files](https://back.nber.org/appendix/w24306/bargaining/). Archive downloads and the intermediate SQLite database stay outside version control. The parser reuses the verified pilot `extract_thread` implementation. It joins the anonymized seller, listing and thread, takes the initial buyer offer, checks the opposing party, and requires manual accept, manual decline, or a counter paired with the uniquely identifiable next seller counter event. See [the original pilot protocol](../pilots/original_pilot.md) for the exclusions and the codebook review. The manifest reports per-reason negotiation and event counts, source hashes, scanned rows, joins, listing deduplication and role/split counts. For bounded runs, supply the exact event-row limit and retain one additional raw row for the last-seller boundary check.

All included historical replies completed before January 1, 2013. Target listings opened on or after that date. Within a listing, one eligible negotiation is chosen by the fixed seed and thread ID. A history and target cannot share a listing. Sellers previously appearing in the two pilots’ answer keys **or history examples** are excluded. All new seller splits use SHA-256 and seed 24306. The original one-fifth development seller partition is retained. Within development, one third are reserved as comparison sellers. Outside development, one quarter are comparison sellers and the rest are potential test sellers. These four roles are disjoint.

## Five and twenty previous decisions

Each counted target must support at least five earlier own-seller listings and five earlier listings from one comparison seller in the same category, all asking between half and twice the target asking price. Complete source archives may optionally be restricted to a predeclared systematic sample of sellers using `--seller-modulus N` (one deterministic bucket of N). This option acts before outcome extraction, is applied identically to both input files, and is recorded in the manifest. Use the default of one to include the entire observed seller frame.

Eligible targets are ordered by a seeded hash of the listing and thread IDs. A prospective test seller’s first three eligible targets are fixed at five before testing their 20-example eligibility. The seller counts toward the deep stratum only if each of the three fixed targets supports 20 earlier own decisions and 20 decisions from a comparison seller. A dev seller contributes one target. The full design selects 1,500 standard sellers and 500 deep sellers, using seeded order within each stratum. Each target receives its seller’s inverse sampling probability as an expansion weight. The deadline run takes up to the stated caps and reports actual counts, including an empty stratum. Missing strata cannot support length effects.

The real and comparison histories use the most recent qualifying decisions within the pre-cutoff period, presented oldest first. To pick a donor efficiently, take at most the first 64 eligible donor sellers in a fixed, category-specific seeded order. Choose the one minimizing the sum of the mean absolute distances in two sorted historical distributions: log asking prices and buyer offer divided by asking price. A seeded tie-breaker uses IDs. The matcher sees prices, timing, counts and category only. For a deep target, the same donor supplies both conditions, and the five examples are the final five in the 20-example history. Donors may be reused; donor IDs and distances are recorded for a sensitivity analysis.

## Reproduce

Run from the checkout root using Python 3.10+.

```sh
# Registered full trial, using the two complete archives.
python3 benchmark/frame.py --kind full \
  --listings raw/anon_bo_lists.csv.gz --threads raw/anon_bo_threads.csv.gz \
  --cache cache/full.sqlite --output runs/full \
  --exclude-previous-frame runs/deadline/frame

# The independent deadline contingency, using the original archive prefixes.
python3 benchmark/frame.py --kind deadline \
  --listings raw/length_lists_prefix.gz --threads raw/length_threads_prefix.gz \
  --listings-limit 800000 --threads-limit 4800000 \
  --cache cache/deadline.sqlite --output runs/deadline

# Expanded listing-prefix frame using every event in the official threads file.
python3 benchmark/frame.py --kind expanded \
  --listings raw/length_lists_prefix.gz --threads raw/anon_bo_threads.csv.gz \
  --listings-limit 800000 --cache cache/all-events-800k-listings.sqlite \
  --output runs/expanded --exclude-previous-frame runs/deadline/frame
```

The cache is fingerprinted against both source files and selected scope. Fresh production data go into their own output directory. A successful freeze writes the data files and checksums before atomically exposing that directory. Existing frames are checked on resumption. Full mode refuses a quota shortfall and cannot operate on the small pilot prefixes.

`development/` and `frame/` contain:

- `requests.jsonl` contains randomized opaque request IDs and model-visible target and historical fields.
- `assignments.jsonl` maps those requests to case IDs and conditions and fingerprints the actual prompt text. Cases, source IDs and condition names stay out of model inputs.
- `answer_key.jsonl` records the observed action and counter price, source identifiers, timestamps, stratum and sampling weight.
- `history_links.jsonl` and `history_records.jsonl` reconstruct genuine and donor histories.
- `manifest.json` records the source, frozen checksums, split sizes and flow. The historical labels are eligible for model input; each target’s answer is reserved for scoring.

The 800,000-listing, 4.8-million-event freeze selected 115 new test sellers, each with three separate targets, giving 1,035 requests per model. It had zero eligible deep sellers after the prior-pilot and separate-donor exclusions. Its disjoint dev set contains 160 requests for 52 sellers. Direct checks against the original CSV rows revalidated 1,741 source negotiations, 2,246 event rows, all 345 test answers and all 1,035 model prompt hashes. This is a bounded contingency frame. The earlier, less restrictive census and the 2,000-seller full design are separately documented.

The expanded prefix frame joins all 47,377,200 event rows against the same 800,000 listings. Excluding the bounded run’s 115 test sellers yielded 978 new sellers and 2,934 held-out offers. Of these, 67 sellers contributed 201 offers eligible for the 20-example comparison. The total is 9,204 requests per model. The three five-example/no-history arms each cover 2,934 offers. The two additional 20-example arms each cover 201. The 596 matched sellers supported up to 33 targets each. These counts describe the available sample before model execution. To keep a later confirmatory test independent of any scored expanded frame, repeat `--exclude-previous-frame` with that frozen frame’s directory.

## Verify the frozen release

The bounded frame's sampler is in commit `cfb7729`. The expanded frame's sampler is in commit `cfee29a`. These versions reproduce the script hashes in their manifests. For an independent check, the current audit reloads the source CSV rows for every negotiation used, reconstructs the first buyer offer and real reply with the documented status decoder, and verifies each blinded prompt, assignment, case and historical sequence. The audit reads the source-row limits in the frame's manifest.

```sh
python3 benchmark/audit_frame.py runs/expanded/frame \
  --listings raw/length_lists_prefix.gz --threads raw/anon_bo_threads.csv.gz \
  --output runs/expanded/frame_audit.json
```

The source uses anonymized item, seller and negotiation identifiers. Seven negotiation IDs in the expanded historical records occur under multiple sellers. Its frozen links uniquely identify each record by seller and negotiation ID together. The full sampler explicitly records seller, listing and negotiation for every historical link.

The complete event file has 34,690,855 opening offer rows across 19,546,308 seller/listing pairs and 921,370 sellers. Counting distinct listings on each side of January 1, 2013 gives 129,729 sellers with at least five earlier listings and three later listings that received opening offers. Requiring 20 earlier listings leaves 58,165. These counts are upper bounds on eligible sellers. They include automatic responses and listings that will fail the price, category, manual-response or study split rules. The census reads the seller, listing, offer type and creation date only. Reproduce it with `python3 benchmark/source_census.py raw/anon_bo_threads.csv.gz`.

The authors describe the records as de-identified and cleared for public release for research. They request citation to Backus, Blake, Larsen and Tadelis (2020), “Sequential Bargaining in the Field: Evidence from Millions of Online Interactions,” *Quarterly Journal of Economics*. The study package includes derived research extracts. Download the upstream archives separately. [NBER data-use notice](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Published article](https://doi.org/10.1093/qje/qjaa003)
