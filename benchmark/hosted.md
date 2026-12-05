# Hosted benchmark jobs

The GitHub Actions workflow calls `python3 benchmark/hosted.py TASK COHORT`. Add `--check` for an offline preflight. Configure `MODAL_MODEL_KEY` as an Actions secret. DeepSeek uses the pinned endpoint and model in the script. Qwen requires repository variables `QWEN_MODEL_URL` (full generation URL) and `QWEN_MODEL_ID` (exact model deployment). Both send one fresh user message with temperature 0 and a 1,024-token output allowance.

- `deepseek stage20` or `qwen stage20` submits 180 frozen requests. The first request tests transport and is retained for scoring.
- `deadline` reuses those same three 60-request shards and adds 855 requests. Previously completed responses survive reruns. Confirm their checkpoint has landed on the branch before launching an extension.
- `expanded` uses a separate 978-seller frame with 9,204 requests. `full` requires the independently audited 2,000-seller frame and 21,000 requests per model.
- `build-frame full` reads both complete NBER gzip archives. It verifies gzip CRCs, computes SHA-256 for both, and verifies the event archive against the independently observed checksum. The listings digest is recorded upon first complete download. The frozen seller hash bucket retains one in ten sellers. Previous pilot sellers and the 115 and 978 prior test sellers are excluded. Sampling stops if the planned strata cannot be filled. The raw archives and temporary database remain outside Git.

Run receipts, raw provider replies and the prompt set for each shard live under `runs/hosted/<provider>/<frame>/`. Each `predictions.jsonl` preserves the first terminal provider reply for each request. Check the model returned by the provider, use all relevant shard logs for the scoring plan, and preserve the Actions run ID. A timeout after dispatch can cause a second provider charge even when the final scoring log has one response per request.
