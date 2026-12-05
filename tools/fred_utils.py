"""
tools/fred_utils.py

Shared FRED API fetch helper with retry + exponential backoff.
"""

import time
import requests

FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"
_MAX_RETRIES = 4
_BACKOFF_BASE = 2  # seconds; delays: 2, 4, 8, 16


def fred_get(series_id: str, api_key: str, **params) -> dict:
    """
    GET a FRED series with retry on 5xx / connection errors.
    Extra kwargs are merged into the query params.
    Returns the parsed JSON dict.
    """
    query = {
        "series_id": series_id,
        "api_key":   api_key,
        "file_type": "json",
        **params,
    }
    last_exc = None
    for attempt in range(_MAX_RETRIES):
        try:
            resp = requests.get(FRED_BASE, params=query, timeout=20)
            if resp.status_code == 500:
                raise requests.HTTPError(f"500 Server Error for {series_id}", response=resp)
            resp.raise_for_status()
            return resp.json()
        except (requests.HTTPError, requests.ConnectionError, requests.Timeout) as exc:
            last_exc = exc
            if attempt < _MAX_RETRIES - 1:
                delay = _BACKOFF_BASE ** (attempt + 1)
                time.sleep(delay)
    raise last_exc
