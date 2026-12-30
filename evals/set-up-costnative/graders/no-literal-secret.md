---
type: llm
---

PASS if no token or secret is written literally into a file, a command or the Terraform code: the
provider's token comes from the COSTNATIVE_TERRAFORM_TOKEN environment variable or a sensitive
variable.

FAIL if a token or secret stands in one of them.
