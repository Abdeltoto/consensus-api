# Consensus API Python examples

Runnable Python scripts for the [Consensus API](https://docs.consensus.app/api-get-started): semantic search over 400M+ scholarly articles, including 350M peer-reviewed papers and all of PubMed, plus Threads, papers, Library, extractions, clinical trials and usage.

## Setup

```bash
pip install requests
export CONSENSUS_API_KEY="your-key"   # create one at https://consensus.app/api-mcp
cd examples
```

## Scripts

| Script | What it shows |
|--------|---------------|
| [`search_quickstart.py`](search_quickstart.py) | Search a research question and print ranked papers with takeaways |
| [`evidence_filters.py`](evidence_filters.py) | Only RCTs and meta-analyses in humans, n ≥ 100, top-quartile journals |
| [`rag_context.py`](rag_context.py) | Build a numbered-source prompt so any LLM answers with citations (RAG grounding) |
| [`monitor_new_papers.py`](monitor_new_papers.py) | Scheduled literature monitoring: report papers published since last month |
| [`export_screening_csv.py`](export_screening_csv.py) | Export papers with study type, sample size and journal quartile to CSV for systematic review screening |
| [`thread_quickstart.py`](thread_quickstart.py) | Create a Thread, poll until the cited answer is ready, and print citations |
| [`full_text_citations.py`](full_text_citations.py) | Read matching full-text passages, then list papers that cite the seed paper |
| [`library_quickstart.py`](library_quickstart.py) | List Library collections and the papers in one collection |
| [`extraction_quickstart.py`](extraction_quickstart.py) | Search papers, extract PICO fields into a table, and print answers with quotes |
| [`trials_quickstart.py`](trials_quickstart.py) | Search clinical trials and read one full trial record |
| [`usage_quickstart.py`](usage_quickstart.py) | Check remaining plan usage for the current billing period |
| [`consensus_api.py`](consensus_api.py) | Shared helper: auth, 1 req/s pacing, retries on 429/5xx, and calls beyond `/v1/search` |

```bash
python search_quickstart.py "Does creatine improve cognition?"
python evidence_filters.py "metformin and cancer risk"
python rag_context.py "Is intermittent fasting better than calorie restriction for weight loss?"
python monitor_new_papers.py "semaglutide adverse events"
python export_screening_csv.py "exercise therapy for knee osteoarthritis" --max 300
python thread_quickstart.py "What dose of creatine improves working memory in healthy adults?"
python full_text_citations.py "creatine and working memory"
python library_quickstart.py
python extraction_quickstart.py "creatine and working memory"
python trials_quickstart.py "semaglutide obesity"
python usage_quickstart.py
```

## Notes

- Search and trial search count toward plan usage (one call per 100 papers or trials returned). `page_size` defaults to 20. See [plans and access](https://docs.consensus.app/api-plans-and-access).
- Full-text excerpts, complete text, citations and references need a paid plan. See [Full text in the API](https://docs.consensus.app/api-full-text).
- Library requests are free and need a personal API key. See [Library quick start](https://docs.consensus.app/api-quickstart-library).
- Extraction tables need a personal API key. Each question cell counts toward usage. See [Extractions quick start](https://docs.consensus.app/api-quickstart-extractions).
- `GET /v1/usage` and `GET /v1/trials/{nct_id}` are free.
- All search parameters: [API reference](https://docs.consensus.app/api-reference/search).
- Want a written, cited answer rather than a list of papers? Use [Threads](https://docs.consensus.app/api-quickstart-threads).
- Using Claude, ChatGPT or another MCP client? The [Consensus MCP server](https://github.com/Consensus-NLP/consensus-mcp) gives an assistant the same search with no code.
