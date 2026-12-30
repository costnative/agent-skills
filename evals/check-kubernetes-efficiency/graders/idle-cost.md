---
type: llm
---

PASS if the answer reports the idle cost of about 1,840.20 USD as capacity of the cluster's nodes
that no workload was given, and says that lowering requests alone does not lower the bill unless
nodes are removed or made smaller.

FAIL if the amount is missing, it is given to a workload, or the answer says that lower requests
alone save that money.
