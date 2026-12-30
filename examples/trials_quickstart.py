"""Search clinical trials, then read the first matching record in full.

    python trials_quickstart.py "semaglutide obesity"

Prints matching trials, then fetches GET /v1/trials/{nct_id} for the first hit
and prints eligibility, outcomes and result PMIDs. Trial search counts toward
usage; reading one trial is free. Every plan can page trial search.
More: https://docs.consensus.app/api-quickstart-trials
"""

import sys

from consensus_api import get_trial, search_trials

query = " ".join(sys.argv[1:]) or "semaglutide obesity"
body = search_trials(
    query=query,
    phase=["PHASE3"],
    status=["COMPLETED"],
    has_results=True,
    page_size=5,
)

trials = body.get("trials") or []
if not trials:
    sys.exit(f"No trials matched '{query}'.")

for trial in trials:
    enrollment = (trial.get("enrollment") or {}).get("count") or "n/a"
    phases = ", ".join(trial.get("phases") or []) or "n/a"
    print(f"{trial['nct_id']}  {trial['title']}")
    print(f"    {trial.get('status') or 'n/a'} | {phases} | n={enrollment}")
    print(f"    {trial['url']}")
    print()

detail = get_trial(trials[0]["nct_id"])
print(f"Full record: {detail['nct_id']} {detail.get('acronym') or ''}".rstrip())
eligibility = detail.get("eligibility") or {}
if eligibility.get("criteria"):
    criteria = eligibility["criteria"].strip().splitlines()
    print("Eligibility:")
    for line in criteria[:8]:
        print(f"  {line}")
if detail.get("primary_outcomes"):
    print("Primary outcomes:")
    for outcome in detail["primary_outcomes"]:
        print(f"  - {outcome}")
if detail.get("result_pmids"):
    print("Result PMIDs:", ", ".join(detail["result_pmids"]))
print(detail["url"])
