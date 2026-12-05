# All five seats back this bet

![premortem: proceed, 96% survival](https://img.shields.io/badge/premortem-proceed%2C%2096%25%20survival-brightgreen)

Survival odds 96%. The biggest remaining risk: no escalation path, raised by the support lead (line 46).

**Verdict: Proceed.** No seat votes to kill and survival odds are 95.5%, at or above 70%.

## Kill memo

It is six months after launch. If “Proposal: Bulk edit for tasks” failed, the panel's best guesses would be:

1. **No escalation path** (support lead, line 46, risk 9). When this breaks for a paying customer, what's the escalation path? There's no runbook and no on-call.

## The panel

| Seat | Vote | Objections | Worst risk |
|---|---|--:|--:|
| CFO | back it | 0 | - |
| Staff engineer | back it | 0 | - |
| Support lead | back it | 1 | 9 |
| Competitor PM | back it | 0 | - |
| Sceptical customer | back it | 0 | - |

## Mitigations, biggest gain first

| # | Fix | Seat | Lines | Survival after |
|--:|---|---|---|--:|
| 1 | Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage. | Support lead | 46 | 100% |

## Objections

### Support lead: back it

- **L46 · No escalation path** (medium, severity 3 x likelihood 3 = 9). When this breaks for a paying customer, what's the escalation path? There's no runbook and no on-call. *Fix:* Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage.

---

Generated locally by [premortem](https://github.com/yashkkapilesh/premortem) from `bulk-edit.md` with 40 deterministic probes. Same input, same verdict.
