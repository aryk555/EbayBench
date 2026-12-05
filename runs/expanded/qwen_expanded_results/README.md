# EbayBench seller readout

On 2,934 held-out offers from 978 sellers, Qwen/Qwen3.8-2.4T-A95B matched 1567/2934 decisions (53.4%) with five examples from the actual seller. Its action accuracy changed by +6.6 points compared with five examples from a similar seller (95% seller-bootstrap interval +4.2 to +9.1).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| Qwen/Qwen3.8-2.4T-A95B | 1567 / 1373 / 218 (each / 2934) | 1852 / 1818 / 1099 (each / 2934) | 1082 / 1116 / 1835 | +3.9 pp (n=1241) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
