"""Minimal helper for the Consensus API, shared by the examples in this folder.

Only depends on `requests`. Reads your key from the CONSENSUS_API_KEY
environment variable (create one at https://consensus.app/api-mcp).
"""

import os
import sys
import time

import requests

BASE_URL = "https://api.consensus.app"
MIN_INTERVAL_S = 1.0  # the API allows 1 request per second on self-serve plans

_last_request = 0.0


def _api_key() -> str:
    key = os.environ.get("CONSENSUS_API_KEY")
    if not key:
        sys.exit("Set CONSENSUS_API_KEY (create one at https://consensus.app/api-mcp).")
    return key


def request(
    method: str,
    path: str,
    max_retries: int = 4,
    retry_server_errors: bool = True,
    **kwargs,
):
    """Call the API and return the JSON body, or None for an empty 204.

    Query lists are sent as repeated parameters. Retries with backoff on 429,
    and on 5xx unless retry_server_errors is False. POST /v1/threads has no
    idempotency key, so a blind 5xx retry can create a second Thread.
    """
    global _last_request
    if "params" in kwargs and kwargs["params"] is not None:
        kwargs["params"] = {
            k: _encode(v) for k, v in kwargs["params"].items() if v is not None
        }

    for attempt in range(max_retries + 1):
        wait = MIN_INTERVAL_S - (time.monotonic() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.monotonic()

        resp = requests.request(
            method,
            f"{BASE_URL}{path}",
            headers={"x-api-key": _api_key()},
            timeout=60,
            **kwargs,
        )
        retryable = resp.status_code == 429 or (
            retry_server_errors and resp.status_code >= 500
        )
        if retryable:
            if attempt == max_retries:
                resp.raise_for_status()
            time.sleep(2 ** attempt)
            continue
        if not resp.ok:
            sys.exit(f"Consensus API error {resp.status_code}: {resp.text[:500]}")
        if resp.status_code == 204 or not resp.content:
            return None
        return resp.json()
    raise RuntimeError("unreachable")


def search(query: str, max_retries: int = 4, **params) -> dict:
    """Call GET /v1/search and return the JSON body.

    Extra keyword arguments are passed through as filters, for example
    year_min=2015, study_types=["rct", "meta-analysis"], human=True.
    List values are sent as repeated parameters (study_types=rct&study_types=meta-analysis).
    Retries with backoff on 429 and 5xx responses.
    """
    clean = {k: v for k, v in params.items() if v is not None}
    clean["query"] = query
    return request("GET", "/v1/search", max_retries=max_retries, params=clean)


def search_all(query: str, max_papers: int = 100, **params):
    """Yield papers across pages until max_papers or the last page.

    Pagination needs a paid plan; on Free you get the first page only.
    """
    page = 0
    seen = 0
    while True:
        body = search(query, page=page, **params)
        for paper in body.get("results", []):
            yield paper
            seen += 1
            if seen >= max_papers:
                return
        if body.get("is_end", True) or body.get("next_page") is None:
            return
        page = body["next_page"]


def usage() -> dict:
    """Call GET /v1/usage and return the JSON body. Free; does not use plan usage."""
    return request("GET", "/v1/usage")


def create_thread(input_message: str, **body) -> dict:
    """Start a Thread with POST /v1/threads and return the dispatch body."""
    payload = {k: v for k, v in body.items() if v is not None}
    payload["input_message"] = input_message
    return request(
        "POST",
        "/v1/threads",
        json=payload,
        retry_server_errors=False,
    )


def get_thread(thread_id: str, **params) -> dict:
    """Poll GET /v1/threads/{thread_id}."""
    return request("GET", f"/v1/threads/{thread_id}", params=params)


def wait_for_thread(dispatch: dict) -> dict:
    """Poll a Thread until status is idle or failed, or max_wait_seconds elapses."""
    thread_id = dispatch["thread_id"]
    poll_after = dispatch.get("poll_after_seconds") or 5
    max_wait = dispatch.get("max_wait_seconds") or 180
    deadline = time.monotonic() + max_wait
    while True:
        body = get_thread(thread_id, interaction_id=dispatch.get("interaction_id"))
        if body.get("status") in ("idle", "failed"):
            return body
        if time.monotonic() >= deadline:
            sys.exit(
                f"Thread {thread_id} still {body.get('status')} after {max_wait}s. "
                f"Open {body.get('url') or dispatch.get('url')}"
            )
        time.sleep(poll_after)


def list_collections() -> dict:
    """List Library collections. Needs a personal API key."""
    return request("GET", "/v1beta/library/collections")


def list_collection_papers(collection_id: int, **params) -> dict:
    """List papers in a Library collection and its subcollections."""
    return request(
        "GET",
        f"/v1beta/library/collections/{collection_id}/papers",
        params=params,
    )


def create_extraction(columns: list, **body) -> dict:
    """Create an extraction table. Returns 202 while cells fill.

    A blind 5xx retry can create a second table, so server errors are not retried.
    """
    payload = {k: v for k, v in body.items() if v is not None}
    payload["columns"] = columns
    return request(
        "POST",
        "/v1beta/extractions",
        json=payload,
        retry_server_errors=False,
    )


def get_extraction(extraction_id: str) -> dict:
    """Poll GET /v1beta/extractions/{extraction_id}."""
    return request("GET", f"/v1beta/extractions/{extraction_id}")


def wait_for_extraction(created: dict) -> dict:
    """Poll an extraction until status is complete."""
    extraction_id = created["extraction_id"]
    poll_after = created.get("poll_after_seconds") or 5
    deadline = time.monotonic() + 600
    while True:
        body = get_extraction(extraction_id)
        if body.get("status") == "complete":
            return body
        if time.monotonic() >= deadline:
            sys.exit(
                f"Extraction {extraction_id} still {body.get('status')} after 600s. "
                f"Open {body.get('url') or created.get('url')}"
            )
        time.sleep(poll_after)


def full_text(**params) -> dict:
    """Call GET /v1/papers/full_text. Paid plans. Pass paper_ids and/or dois."""
    return request("GET", "/v1/papers/full_text", params=params)


def citations(**params) -> dict:
    """Call GET /v1beta/papers/citations. Paid plans. Pass paper_ids and/or dois."""
    return request("GET", "/v1beta/papers/citations", params=params)


def references(**params) -> dict:
    """Call GET /v1beta/papers/references. Paid plans. Pass paper_ids and/or dois."""
    return request("GET", "/v1beta/papers/references", params=params)


def search_trials(**params) -> dict:
    """Call GET /v1/trials/search. Pass query and/or filters."""
    return request("GET", "/v1/trials/search", params=params)


def get_trial(nct_id: str) -> dict:
    """Call GET /v1/trials/{nct_id}. Free."""
    return request("GET", f"/v1/trials/{nct_id}")


def _encode(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]  # requests repeats the parameter for lists
    return value
