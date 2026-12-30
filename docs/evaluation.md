# Routing evaluation

## Experiment

The same 24 [fictional requests](../demo/cases.json) are evaluated twice. Each row contains title, description, expected category and expected priority. Only the first two fields reach the router. [Original predictions](../demo/baseline.json) were recorded from the local fallback at [b2c85e6](https://github.com/haiderr2004/AI-Ticketing-System/commit/b2c85e6ce6644c0dd97f56ef44f244cb1aba5945) using isolated imports with no model. The benchmark checks fixture order before comparing labels.

Run `python3 demo/review.py` to rebuild the HTML. An exact match requires both category and priority for the same row. The original had 12/24 joint matches, the revision 21/24. That is nine more correct pairs on this development set. No timing or money saved has been measured.

## Decision order

1. Prefer explicit security phrases, then choose the category with the most whole-phrase matches. Ties use rule order.
2. When none match, compare the request to 18 fictional examples in six categories. Use binary term frequency and smoothed inverse document frequency. Cosine similarity measures overlap in weighted vocabulary.
3. Require at least two shared terms, similarity of 0.55 and a lead of 0.20 over a competing eligible category. Otherwise use general support. The thresholds are engineering choices, not calibrated probabilities.
4. Determine priority separately. Explicit outage language wins. VPN alone does not imply urgency. Negation and context still cause errors.
5. Match one guide by keyword count. A missing guide produces the escalation checklist. Guide selection is separate from category. A valid citation proves which guide was supplied, not whether the output followed it.

## Failure review

| Case | What went wrong | Technician response |
|---|---|---|
| 4113 | “Across two teams” triggered a software rule. | Confirm bounce details, redirect to mail and preserve the error. |
| 4120 | The security key description lacked a recognized access phrase. | Verify the affected sign-in method and requester. |
| 4123 | A branch portal problem had insufficient signals for outage severity. | Check another user, locations and monitoring before escalation. |

## What to measure next

Use a second author to label unseen examples before tuning. Separate similar paraphrases by incident family. Repeat the three local comparisons on that held-out set and add a separately measured model run. Report class counts, critical misses, incorrect actions, fallback frequency, review edits and median end-to-end time. Never count an unavailable model response as model success.

The current cases were visible during development and share language with examples. They are regression tests. A user correction is saved only in the demo session. It is never silently promoted into training data.

## Isolating the contribution of similar cases

Run `python3 demo/compare.py` from the repository root. The script reads the recorded baseline and checks that the ticket titles and bodies still match. It temporarily replaces only the nearest-case lookup with a function returning no match. It then restores that function and reruns the same requests. Both runs use the same priority logic and reference labels.

| Local method | Category | Priority | Both |
|---|---:|---:|---:|
| Original predictions | 13 | 19 | 12 |
| Revised rules alone | 16 | 23 | 16 |
| Revised rules plus case matching | 21 | 23 | 21 |

Case matching moved five medium-priority requests out of general support. Cases 4104, 4105, 4106, 4109 and 4112 went to networking, access requests, printing, infrastructure and hardware respectively. No priority changed. These findings apply only to the 24 development inputs.

Case 4113 illustrates a design tradeoff. A direct software rule fires before similarity search runs. Adding more examples to the case library cannot fix this particular route while that rule wins. A useful next test would contrast “two teams reported mail failures” with “Microsoft Teams calls fail” and include unseen wording from a second reviewer.
