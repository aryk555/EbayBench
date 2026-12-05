# Objective Valkyrie and Harbor rerun

Each task gives a language model one real buyer offer in one condition. The provided agent formats a fresh prompt, sends it to the pinned endpoint and records the first terminal provider reply. Afterward a **separate verifier sandbox** compares the provider's raw reply with the manual action taken by the historical eBay seller. The offer, prior decisions and opaque request ID are the only data in the task instructions. The agent bundle contains the inference code and contract. The hidden file `tests/key.json` contains the seller's action and counter price, the listing price, the request and prompt fingerprints, and the assignment needed for paired analysis. This design assumes the supplied runner and isolated sandbox. Someone who downloads the entire dataset can inspect the historical answers.

## Check locally without calling a model

From the repository root, set `VALK_PYTHON` to the Python interpreter containing the Valkyrie SDK. Validation used `valkyrie-cli` 2026.12.2, SDK 0.46.0, and `uv` on the path.

```sh
CHECK_DIR=$(mktemp -d)
"$VALK_PYTHON" benchmark/valk_grade.py prepare \
  --frame runs/deadline/development --limit-cases 3 --out "$CHECK_DIR/dev" \
  --provider deepseek --model deepseek-chat --temperature 0
python3 benchmark/tests/test_valk_grade.py "$CHECK_DIR/dev/dataset" "$CHECK_DIR/qa"
valk dataset check "$CHECK_DIR/dev/dataset" \
  --details "$CHECK_DIR/qa/price/details.json" --rewards "$CHECK_DIR/qa/price/reward.json" --json
```

This check exported three real development offers in nine independent tasks. It supplied deliberately constructed provider replies solely to test the grader. Correct actions earned one and wrong actions earned zero. The real seller countered at $27.99 on a $29.99 listing. The test reply countered at $25.99, giving a $2.00 absolute error, or 6.66889% of the listing price, on one eligible offer. A malformed terminal reply counted as incorrect. An absent receipt counted as missing. The official dataset check ran its metric with zero warnings and zero problems. No model inference took place in this validation.

## Run a scored model evaluation

The following exports the sealed 20-seller, 180-context checkpoint. The CLI prints the generated agent directory. Set `DEEPSEEK_MODEL_URL` to your deployment’s full HTTPS chat-completions URL. Set `AGENT_DIR` to that path, and `SECRET_NAME` to the provider credential already stored in the Valkyrie organization. The endpoint, temperature, and output limit match the hosted DeepSeek lane.

```sh
"$VALK_PYTHON" benchmark/valk_grade.py prepare \
  --frame runs/deadline/frame --cases runs/deadline/stage20_cases.txt \
  --out cloud-runs/deepseek-graded-stage20 --provider modal \
  --model deepseek-ai/DeepSeek-V4.1-Flash-1017 --temperature 0 --max-output-tokens 1024 \
  --endpoint "$DEEPSEEK_MODEL_URL"
valk run start --benchmark ebaybench \
  --dataset ./cloud-runs/deepseek-graded-stage20/dataset --agent "$AGENT_DIR" \
  --provider modal --concurrency 16 --secret EBAYBENCH_MODEL_TOKEN "$SECRET_NAME"
valk run results "$RUN_ID" --output graded-results.json
valk run download "$RUN_ID" --output graded-outputs
```

Use the desired audited frame directory without `--cases` to export all its cases. A new execution makes new model calls. Keep it as a separate run with its own run ID. The transport-only job remains available for sharded collection.

## Interpret the results

The primary personalization comparison is the difference between `own5_action_accuracy_pct` and `matched5_action_accuracy_pct`, shown directly as `paired5_matched5_delta_pp`. These dashboard scores weight each observed offer equally. The full-trial analysis applies its registered stratum weights and resamples sellers for uncertainty. Use `benchmark/analysis.py` on the downloaded prediction logs for the official full-study estimates.

- Each condition reports tested, terminal, missing, invalid and correct counts. If the platform omits a failed task, the sealed case/condition roster still counts it as missing. Accuracy is withheld until every requested context has a terminal receipt.
- Counter recall uses real seller counters as the denominator. Conditional median error uses only offers where both the model and seller countered. Each error equals 100 times the absolute dollar error divided by the listing price.
- Paired metrics include fixes, spoiled predictions, differences against no history, and shared-true-counter counts and median errors when every condition countered. Rates with zero eligible offers are absent. The all-condition pooled accuracy includes multiple evaluations of the same offer.

[Valkyrie dataset format](https://docs.valkyrie.vals.ai/benchmarks/datasets) · [Result and artifact downloads](https://docs.valkyrie.vals.ai/runs/results-and-outputs)
