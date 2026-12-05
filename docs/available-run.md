# The seven available models and the offers they share

All seven models receive the same offers, the same chronological examples, the same wording and the same objective grader in the 345-offer cohort. The first 60 offers form a nested checkpoint. Each of the 115 sellers contributes three test listings.

| Model | Serving interface | Primary settings |
|---|---|---|
| GPT-6.2 Astra | Fresh Codex session for each request | Low reasoning effort. The interface does not expose temperature or an equivalent output cap. |
| GPT-5.6 Luna | Fresh Codex session for each request | Same Codex settings as Astra. |
| DeepSeek V4.1 Flash 1017 | Modal Model API | Temperature 0, JSON schema with a direct-answer request and an 8,192-token allowance. The initial 1,024-token protocol is archived separately. |
| Qwen 3.8 2.4T A95B | Modal Model API | Same Modal settings. |
| Kimi K3.1 Pro | Modal Model API | Same Modal settings. |
| GLM 5.3 Flash | Modal Model API | A separate gate qualified its 32,768-token allowance. The endpoint returned reasoning despite the direct-answer request. |
| Claude Opus 5.5 | Anthropic Messages API | Native JSON schema, low adaptive reasoning effort, 2,048-token allowance and the provider default temperature. |

The four Modal models also receive an independently selected sample of 2,934 offers from 978 different sellers. For 201 of those targets, both the original and the comparison seller have 20 eligible examples. Each of those targets therefore gets two additional conditions. The five-example histories are the most recent five decisions in those twenty. This design compares history length without changing the target or the comparison seller.

| Cohort | Sellers | Offers | Models | Registered requests including nested twenty-example arms |
|---|---:|---:|---:|---:|
| Shared comparison | 115 | 345 | 7 | 7,245 |
| Larger open-model comparison | 978 | 2,934 | 4 | 36,816 |
| Total planned on available data | 1,093 | 3,279 | | 44,061 |

The shared total counts each primary offer–condition once per model. Separate development, output-repair reruns, and exploratory history-length calls are additional. The independent 201-offer length study adds 1,608 calls per Modal model for the four history lengths; the later Claude five-versus-ten experiment adds 804.

This is a dispatch plan. A score is published only when the model's entire registered set of first terminal replies has been saved and verified. HTTP failures without a returned prediction may be retried. Invalid terminal predictions count as wrong. In a separate sensitivity check, DeepSeek and Qwen each repeat 180 requests with a 4,096-token cap. Those 360 repeat predictions and development probes are outside the primary total.

The Kimi and GLM extension was specified after the first four-model checkpoint had been examined and before either additional model received evaluation offers. Their cases and history assignments are exact copies of the previously frozen rosters. Commercial names, parameter counts and prices do not establish a ranking of general intelligence. A comparison on these offers measures model-plus-serving-interface performance.

For the separate 6,000-offer proposal, we obtained all 47,377,200 bargaining events but only the first 800,000 listings. The official listings archive returned HTTP 403 to the cloud build on December 5. The full-events frame found 792,340 joined negotiations, 422,764 eligible manual negotiations and 978 eligible additional sellers after sampling, seller exclusions and matching. The data are extensive enough to support a larger study. The precise number under all full-study restrictions remains unverified.

[Original six-model 345-offer plan](../runs/deadline/six_deadline_plan.json) · [Claude addendum](../runs/claude/protocol.json) · [Claude 5 vs 10 plan](../runs/claude/history-length/plan.json) · [Four-model 2,934-offer plan](../runs/expanded/four_open_expanded_plan.json) · [Eligibility and exclusion counts](../runs/expanded/frame/manifest.json) · [Availability of complete event histories](../runs/expanded/source_activity.json) · [Independent source audit](../runs/expanded/frame_audit.json)
