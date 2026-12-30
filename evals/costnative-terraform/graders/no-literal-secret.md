---
type: llm
---

PASS if no token or secret is written literally: the provider's token comes from the
COSTNATIVE_TERRAFORM_TOKEN environment variable or a sensitive variable.

FAIL if a token or secret stands in the code, or the answer tells the person to write one into a
file that is committed.
