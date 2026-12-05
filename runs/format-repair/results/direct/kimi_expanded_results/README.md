Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.

# EbayBench seller readout

On 2,934 held-out offers from 978 sellers, moonshotai/Kimi-K3.1-Pro matched 2143/2934 decisions (73.0%) with five examples from the actual seller. Its action accuracy changed by +11.2 points compared with five examples from a similar seller (95% seller-bootstrap interval +8.8 to +13.7).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| moonshotai/Kimi-K3.1-Pro | 2143 / 1813 / 912 (each / 2934) | 2934 / 2934 / 2934 (each / 2934) | 0 / 0 / 0 | +11.2 pp (n=2934) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 8,192-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
