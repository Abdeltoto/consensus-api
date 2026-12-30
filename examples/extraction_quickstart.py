"""Search for papers, then extract the same PICO fields from each one.

    python extraction_quickstart.py "creatine and working memory"

Creates a small extraction table, polls until it is complete, and prints each
answer with the first supporting quote. Needs a personal API key. Each question
cell counts toward plan usage.
More: https://docs.consensus.app/api-quickstart-extractions
"""

import sys

from consensus_api import create_extraction, search, wait_for_extraction

query = " ".join(sys.argv[1:]) or "creatine and working memory"
papers = search(query, study_types=["rct"], human=True, page_size=2)["results"]
paper_ids = [paper["paper_id"] for paper in papers if paper.get("paper_id")]
if not paper_ids:
    sys.exit("Search returned no paper_id values to extract from.")

created = create_extraction(
    [
        {"preset": "population"},
        {"preset": "intervention"},
        {"preset": "comparison"},
        {"preset": "outcome_measured"},
    ],
    name=f"PICO: {query}",
    paper_ids=paper_ids,
)
print(f"Extraction {created['extraction_id']} is {created['status']}")
print(created["url"])
print(f"Polling every {created.get('poll_after_seconds') or 5}s...\n")

table = wait_for_extraction(created)
columns = table["columns"]
for row in table["rows"]:
    paper = row["paper"]
    print(paper.get("title") or paper["paper_id"])
    for column in columns:
        cell = row["cells"].get(column["column_id"], {})
        status = cell.get("status")
        value = cell.get("value")
        print(f"  {column['name']}: {value if status == 'answered' else status}")
        quotes = cell.get("quotes") or []
        if quotes:
            print(f"    \"{quotes[0]['text']}\"")
    print()
