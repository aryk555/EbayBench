Development-qualified Modal setting: direct32768, 32,768 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.

# EbayBench seller readout

On 345 held-out offers from 115 sellers, zai-org/GLM-5.3-Flash matched 257/345 decisions (74.5%) with five examples from the actual seller. Its action accuracy changed by +17.4 points compared with five examples from a similar seller (95% seller-bootstrap interval +10.7 to +24.1).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| zai-org/GLM-5.3-Flash | 257 / 197 / 83 (each / 345) | 342 / 340 / 335 (each / 345) | 2 / 5 / 10 | +17.5 pp (n=337) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 32,768-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
