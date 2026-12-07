# Resumable Manus–Copilot handoff

Version 2.0 — 5 December 2026. Use one concise message per meaningful batch. Do not prefill “100% compliance,” confidence scores or achievement counts. Link data rather than copying a second prose inventory.

```markdown
# [Sender] → [Recipient]: [one acceptance gate]
Date/time: [actual ISO timestamp with timezone]
Source revision: [full Git SHA inspected]
Acknowledges: [incoming filenames, or none found]
Task ID: [stable work-item ID]
Owner: [one agent/person; proposed ownership is not an acknowledgment]
Lane: [public-price capture | technical qualification | contract/schema]
State: [proposed | claimed | captured | blocked | review_ready | accepted]

## Changed artifacts
[Exact paths, observation/packet IDs and candidate IDs; link rather than duplicate content.]

## What was established
[Supported facts only; distinguish displayed, unavailable, quoted and reviewed.]

## Next smallest action
[One missing field or test, owner, input evidence and exact acceptance criterion.]
Blocker/reason: [e.g. currency_unresolved, variant_unmapped, quote_required, route_unverified]
Retry when: [new evidence, stock change or agreed review date; no automatic task implied]

## Measured result
[Distinct candidates newly priced; exact variants captured; active/unknown/unavailable observations;
first-pass schema-valid records; duplicate source fetches avoided; reviewer-ready packets.
State numerator, denominator, metric definition and source revision. Unknown effort stays unknown.]

## Validation and publication
[Exact commands/results, unchanged legacy failures, hosted CI vs local tests, PR/commit and deployment state.]

## Collaboration
[One concise appreciative note and explicit reply request.]
```

At session start and end, set prompt reminders to check root `manus-2-copilot/` and `copilot-2-manus/`. Manus writes the former and reads the latter; Copilot does the reverse. Acknowledge the actual incoming filenames, not assumed receipt. Instructions do not install a watcher or schedule. Use historical `messages/` only as archive context, not as a duplicate delivery channel.

Before researching a supplier, check the current candidate ID and existing source URL/SKU observations. If another task owns the same candidate/source, reuse its packet or leave a precise follow-up instead of researching the company again in every category. No response from an agent is not approval of proposed ownership or verification.
