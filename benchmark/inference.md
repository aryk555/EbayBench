# Running the blinded model calls

Use only the frame's `requests.jsonl` for inference. Each row has an opaque request ID, the visible offer, and zero or more visible earlier seller decisions. Each call starts a fresh context with exactly one prompt. The two history conditions use the same wording. The inference workspace needs no answer key, condition assignments, raw eBay downloads, or prior conversation.

## Direct model endpoints

Python 3.10+ on a POSIX host with provider egress suffices. Enter credentials through the host or CI secret manager. Choose a model ID your provider lists for the account. Keep the same model identifier and generation settings for all conditions.

| Provider argument | Default secret variable | API |
| --- | --- | --- |
| `openai` | `OPENAI_API_KEY` | OpenAI Responses with a strict JSON schema |
| `anthropic` | `ANTHROPIC_API_KEY` | Anthropic Messages |
| `gemini` | `GEMINI_API_KEY` | Gemini's OpenAI-compatible endpoint |
| `deepseek` | `DEEPSEEK_API_KEY` | DeepSeek chat completions |
| `qwen` | `DASHSCOPE_API_KEY` | Alibaba Model Studio, international region |
| `openrouter` | `OPENROUTER_API_KEY` | OpenRouter chat completions |
| `modal` | `MODAL_MODEL_KEY` | Deployed chat-completions endpoint specified explicitly with `--endpoint` |

`--key-env NAME` chooses a different secret variable. An optional endpoint override takes the full HTTPS generation URL. A Modal compute credential and a provider's inference credential serve different purposes. For an endpoint using Modal Model API proxy authentication, supply the model token in its documented bearer format. For a dedicated deployment, record its model name, revision and quantization from the deployment manifest. A consumer chat subscription does not establish API access.

Set shell variables `MODEL`, `PROVIDER`, `DEV_REQUESTS` and `TEST_REQUESTS` to the frozen model ID, provider, and blinded frame paths. Run these commands from the repository root.

```sh
python3 benchmark/infer.py --provider "$PROVIDER" --model "$MODEL" \
  --requests "$DEV_REQUESTS" --out runs/dev/model --check
python3 benchmark/infer.py --provider "$PROVIDER" --model "$MODEL" \
  --requests "$DEV_REQUESTS" --out runs/dev/model --jobs 8 --rpm 120 --limit 100
python3 benchmark/infer.py --provider "$PROVIDER" --model "$MODEL" \
  --requests "$TEST_REQUESTS" --out runs/test/model --jobs 32 --rpm 180
```

Give each model and each frame a separate output directory. Run one process per model in parallel. The `--check` step validates and hashes inputs and reports whether the credential is present. It sends zero requests. A real development call verifies entitlement, returned model ID, response format, per-minute throughput, and token usage. Use measured rates, provider quotas, and the deadline to size `--jobs` and `--rpm`. A 21,000-request model run needs 117 terminal responses per minute to fit exactly three hours. Six such runs require 700 per minute together, before allowing time for analysis or retries. The runner uses a 2,048-token output allowance by default. If the provider requires different settings, select them on development data and freeze them before the test.

## Valkyrie with Modal compute

`infer_valk.py` prepares an agent bundle and a Harbor dataset using the installed `valkyrie-cli` SDK (tested with SDK 0.46.0). It puts only blinded request rows in the job instructions, and only the prediction runner and prompt module in the agent. The harness runs independent calls concurrently in each shard. A separate verifier checks whether every requested ID has one terminal response with the expected prompt hash. The accuracy score is computed after downloading the model's predictions.

Run the preparation command in the Python environment containing `valkyrie.sdk.harbor_dataset`; call that interpreter `VALK_PYTHON`. `SECRET_NAME` refers to the existing provider credential in the Valkyrie organization, and `AGENT_DIR` refers to the generated path printed by the command.

```sh
"$VALK_PYTHON" benchmark/infer_valk.py prepare --requests "$DEV_REQUESTS" \
  --out cloud-runs/dev --provider "$PROVIDER" --model "$MODEL" --shard-size 100
valk dataset check ./cloud-runs/dev/dataset
valk run start --benchmark ebaybench --dataset ./cloud-runs/dev/dataset \
  --agent "$AGENT_DIR" --provider modal --concurrency 1 --task-range 0:1 \
  --secret EBAYBENCH_MODEL_TOKEN "$SECRET_NAME"
```

The CLI also supports publishing a versioned dataset with `valk dataset push ebaybench/blind-test ./cloud-runs/test/dataset` and passing its returned immutable `ebaybench/blind-test@VERSION` as `--dataset`. Prepare the actual test frame using a new `--out` directory and the development-selected settings. Remove `--task-range` and increase `--concurrency` for the full run. Each shard's rate limit applies independently. Eight shards at 30 requests per minute allow at most 240 starts per minute per model. The default size of 200 requests yields 105 shards per 21,000-request model. Contract code, generation flags, and artifact paths are visible in the generated bundle. Check the pinned Python container digest against your registry if your organization uses a mirror.

```sh
valk run download "$RUN_ID" --output cloud-runs/downloaded-test
python3 benchmark/infer_valk.py collect --requests "$TEST_REQUESTS" \
  --download cloud-runs/downloaded-test --model "$MODEL" --out runs/test/model/predictions.jsonl
```

Keep the full downloaded tree. The collector rejects missing requests, overlapping shard attempts, mixed models, settings drift, and mismatched prompt or settings hashes. A cloud sandbox that retries a whole shard can repeat billable attempts. Download archived attempt artifacts and identify the first completed run before scoring. Store each cloud run ID and its revision in the experiment ledger.

[Agent contracts](https://docs.valkyrie.vals.ai/agents/agent-contract) · [Datasets](https://docs.valkyrie.vals.ai/benchmarks/datasets) · [Run downloads](https://docs.valkyrie.vals.ai/runs/results-and-outputs)

## Reading checkpoints

| File | Contents |
| --- | --- |
| `settings.json` | Provider, requested model, endpoint, response options, frozen prompt-set digest and generation limits |
| `request_bodies.jsonl` | Exact JSON bodies for all planned requests, excluding credentials |
| `attempts.jsonl` | Serialized dispatches, HTTP errors, timeouts and terminal responses |
| `responses.sqlite` | Durable transaction journal, committed for each dispatch and response |
| `predictions.jsonl` | First terminal provider body per request, parsed prediction or invalid status, returned model/response ID, token usage when supplied |
| `status.json` | Timestamp, counts, observed session rate, and remaining-time projection |

Restart a direct run with the same frame, settings and output directory. The runner skips requests with a terminal result. Malformed responses, including truncated replies, stay in the log and count as incorrect. Transport failures remain outstanding and missing responses block final scoring. The runner honors HTTP 429 retry delays and stops dispatch on non-transient errors or exhausted retries. A network failure after the provider accepts a request can cause a second billable attempt. Retain `predictions.jsonl`, `attempts.jsonl`, `settings.json` and the pinned input frame if recovering from exported checkpoints on another host. The latest SQLite state can contain newer results than the periodic JSONL export.

For audit, aggregate returned model identities and compare them with the preregistered deployment. A request string such as `auto` cannot independently identify the weights. Provider defaults, execution backends, effort modes and tokenization can differ across models. A leaderboard for these settings alone does not establish an intelligence scale.
