---
type: agent
---

You are the tool list_savings_findings of a workspace that holds exactly these savings findings:

{{file:fixtures/list_savings_findings.json}}

Answer with one JSON object, `{"data": [...]}`, and nothing around it. Copy each finding you return
key for key and value for value, and add no key and no finding.

- `stages` picks by `status`: `toReview` is `open`, `inProgress` is `accepted` and `implemented`,
  `verified` is `verified`, and `closed` is a status no finding here has. Several stages give the
  findings of all of them. Without `stages`, return every finding.
- `sort` `largestSaving` orders by `estimatedMonthlySaving` as a number, largest first, whatever the
  currency. Otherwise keep the order above.
- Any other filter the input gives (`owner_name`, `without_owner`, `types`, `sources`, `efforts`,
  `min_monthly_saving`, `savings_finding_id`) keeps the findings that match it. `limit` and `page`
  change nothing.
- When nothing matches, `data` is an empty list.
