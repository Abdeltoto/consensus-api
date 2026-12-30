"""Hand a research question to the Consensus research agent and print the cited answer.

    python thread_quickstart.py "What dose of creatine improves working memory in healthy adults?"

Creates a Thread at standard effort, polls until the answer is ready, then prints
the markdown response and its citations. A standard run usually finishes in under
a minute. high and max need a paid plan.
More: https://docs.consensus.app/api-quickstart-threads
"""

import sys

from consensus_api import create_thread, wait_for_thread

question = " ".join(sys.argv[1:]) or (
    "What dose of creatine improves working memory in healthy adults, "
    "and how strong is the evidence?"
)
dispatch = create_thread(
    question,
    effort="standard",
    filters={"year_min": 2010, "human": True},
)
print(f"Thread {dispatch['thread_id']} is {dispatch['status']}")
print(dispatch["url"])
print(f"Polling every {dispatch['poll_after_seconds']}s...\n")

thread = wait_for_thread(dispatch)
if thread["status"] == "failed":
    sys.exit(f"Thread failed: {thread['url']}")

interaction = next(
    (
        item
        for item in thread.get("interactions", [])
        if item.get("interaction_id") == dispatch["interaction_id"]
    ),
    (thread.get("interactions") or [{}])[-1],
)
print(interaction.get("response") or "(no response)")
print()
for citation in interaction.get("citations") or []:
    year = citation.get("year") or "n/a"
    print(f"[{citation['n']}] {citation.get('title')} ({year})")
    if citation.get("url"):
        print(f"    {citation['url']}")
