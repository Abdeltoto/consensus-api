"""Print remaining Consensus usage for the current billing period.

    python usage_quickstart.py

GET /v1/usage is free and does not count toward plan usage. Call it before a
large job, or after a request is refused for usage.
More: https://docs.consensus.app/api-reference/get-usage
"""

from consensus_api import usage

body = usage()
print(body.get("summary") or body)
if body.get("upgrade_instructions") and not body.get("has_usage_remaining", True):
    print(body["upgrade_instructions"])
