"""Find a paper, read matching full-text passages, then list papers that cite it.

    python full_text_citations.py "creatine and working memory"

Search is available on every plan. Complete text and citations need a paid plan.
More: https://docs.consensus.app/api-quickstart-papers
"""

import sys

from consensus_api import citations, full_text, search

query = " ".join(sys.argv[1:]) or "creatine and working memory"
papers = search(query, open_access=True, page_size=10)["results"]
seed = next((paper for paper in papers if paper.get("full_text_available")), None)
if not seed:
    sys.exit("No open-access paper with full_text_available in the first page.")

print(f"Seed: {seed['title']}")
print(f"paper_id: {seed['paper_id']}")
print(seed.get("url"))
print()

passages = full_text(paper_ids=[seed["paper_id"]], query=query, max_passages=3)
result = (passages.get("results") or [{}])[0]
print(f"Full text status: {result.get('status')}")
for passage in result.get("passages") or []:
    section = passage.get("section") or "n/a"
    print(f"- [{section}] {passage['text'][:280]}")
print()

citing = citations(paper_ids=[seed["paper_id"]], page_size=5, sort="most_cited")
print(f"Citing papers ({len(citing.get('results') or [])} shown):")
for paper in citing.get("results") or []:
    year = paper.get("publish_year") or "n/a"
    print(f"- {paper['title']} ({year}, {paper.get('citation_count', 0)} citations)")
    print(f"    {paper.get('url')}")
