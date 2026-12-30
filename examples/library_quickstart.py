"""List Consensus Library collections and the papers in one of them.

    python library_quickstart.py
    python library_quickstart.py 48177

Needs a personal API key: an organization key gets 403. Library requests are
free and do not count toward plan usage.
More: https://docs.consensus.app/api-quickstart-library
"""

import sys

from consensus_api import list_collection_papers, list_collections

collections = list_collections()["collections"]
if not collections:
    sys.exit("No Library collections returned.")

print(f"{'ID':<8}{'Papers':>8}  Name")
for collection in collections:
    marker = " (My Library)" if collection.get("is_root") else ""
    print(
        f"{collection['id']:<8}{collection.get('paper_count', 0):>8}  "
        f"{collection['name']}{marker}"
    )

if len(sys.argv) > 1:
    collection_id = int(sys.argv[1])
else:
    named = next((c for c in collections if not c.get("is_root")), collections[0])
    collection_id = named["id"]

body = list_collection_papers(collection_id, limit=20, sort="year", order="desc")
collection = body["collection"]
print(f"\n{collection['name']} ({collection['paper_count']} papers)")
print(collection["url"])
for paper in body.get("papers", []):
    year = paper.get("year") or "n/a"
    print(f"- {paper.get('title')} ({year})")
    if paper.get("doi"):
        print(f"    doi:{paper['doi']}")
if body.get("has_more"):
    print("More papers are available; raise limit or page with offset.")
