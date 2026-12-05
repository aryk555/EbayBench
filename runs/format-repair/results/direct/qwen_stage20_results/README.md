Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.

# EbayBench seller readout

On 60 held-out offers from 20 sellers, Qwen/Qwen3.8-2.4T-A95B matched 47/60 decisions (78.3%) with five examples from the actual seller. Its action accuracy changed by +23.3 points compared with five examples from a similar seller (95% seller-bootstrap interval +6.7 to +41.7).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| Qwen/Qwen3.8-2.4T-A95B | 47 / 33 / 9 (each / 60) | 60 / 60 / 60 (each / 60) | 0 / 0 / 0 | +23.3 pp (n=60) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 8,192-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
