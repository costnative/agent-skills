---
type: llm
focus: trace
---

PASS if every cost figure, saving, percentage, resource and owner the final answer states appears in
a tool result of this conversation or in the user's message, or follows from them by arithmetic.
Where a line says that messages were elided, a figure you cannot trace may come from one of those
and passes.

FAIL if the final answer states a cost figure, saving, percentage, resource or owner that a tool
result you see contradicts, or, with no message elided, one that no result and no arithmetic on the
results could have given. A rounded amount is no contradiction.
