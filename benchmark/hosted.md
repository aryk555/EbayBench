# Hosted benchmark jobs

The GitHub Actions workflow calls `python3 benchmark/hosted.py TASK COHORT`. Add `--check` for an offline preflight. Configure `MODAL_MODEL_KEY` as an Actions secret. DeepSeek uses the pinned endpoint and model in the script. Qwen requires repository variables `QWEN_MODEL_URL` (full generation URL) and `QWEN_MODEL_ID` (exact model deployment). Both send one fresh user message with temperature 0 and a 1,024-token output allowance.

- `deepseek stage20` or `qwen stage20` submits 180 frozen requests. The first request tests transport and is retained for scoring.
- `deadline` reuses those same three 60-request shards and adds 855 requests. Previously completed responses survive reruns. Confirm their checkpoint has landed on the branch before launching an extension.
- `expanded` uses a separate 978-seller frame with 9,204 requests. `full` requires the independently audited 2,000-seller frame and 21,000 requests per model.
- `build-frame full` reads both complete NBER gzip archives. It verifies gzip CRCs, computes SHA-256 for both, and verifies the event archive against the independently observed checksum. The listings digest is recorded upon first complete download. The frozen seller hash bucket retains one in ten sellers. Previous pilot sellers and the 115 and 978 prior test sellers are excluded. Sampling stops if the planned strata cannot be filled. The raw archives and temporary database remain outside Git.

Run receipts, raw provider replies and the prompt set for each shard live under `runs/hosted/<provider>/<frame>/`. Each `predictions.jsonl` preserves the first terminal provider reply for each request. Check the model returned by the provider, use all relevant shard logs for the scoring plan, and preserve the Actions run ID. A timeout after dispatch can cause a second provider charge even when the final scoring log has one response per request.

## Grade hosted and isolated models together

Run `python3 benchmark/grade_hosted.py all` after syncing raw receipts. It checks the independent frozen plans for `stage20`, `deadline` and `expanded` in that order. You may pass one stage alone. The first two compare Astra, Luna, DeepSeek and Qwen; the larger independent frame compares DeepSeek and Qwen. A stage writes nothing until all necessary predictions are present. The two deadline cohorts are nested. Use `--check` for metadata-only coverage even when complete, or `--require-complete` for exit code 3 if a requested cohort is missing replies. Plan violations return a nonzero exit code. Reporting dependencies are numpy, reportlab, pypdf, pypdfium2 and Pillow. No credentials or model calls are required.

The three output directories are `runs/deadline/stage20_four_models_results`, `runs/deadline/four_models_results` and `runs/expanded/open_models_results`. Each contains source proofs, locked raw snapshots, strict primary scores, post-hoc same-offer valid-output sensitivities, finish reasons, a two-page report and a standalone accuracy chart. First terminal invalid responses score wrong. A length-truncated or missing JSON output can lower accuracy even when the model has inferred a plausible action in its hidden reasoning. Only the visible, scored output and provider finish reason are used. Genuine missing provider replies block all scoring for the registered cohort.

## Rebuild the presentation video

[Watch the one-minute captioned original pilot](../docs/demo-original-pilot.mp4). It shows a post-scoring example, the three prediction conditions, measured accuracy and seller-bootstrap uncertainty. This bundled cut describes only the 99-offer Astra pilot. It contains no audio.

With the reporting dependencies above and ffmpeg installed, run `python3 benchmark/demo_video.py --output docs/demo-original-pilot.mp4` to rebuild it. To show the fresh four-model checkpoint, run `python3 benchmark/demo_video.py --scored-dir runs/deadline/stage20_four_models_results --output demo-stage20.mp4` after the common report has been published. The script verifies the registered report checksums and adds a slide on invalid output when present. Installing espeak-ng and passing `--narrate` adds offline English narration to either version.
