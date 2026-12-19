import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

API_URL = "http://localhost:8000/v1/readings"

class RetryableHTTPError(Exception):
    pass

@retry(
    retry=retry_if_exception_type((RetryableHTTPError, requests.RequestException)),
    wait=wait_exponential_jitter(initial=0.5, max=16),
    stop=stop_after_attempt(7),
    reraise=True,
)
def fetch_page_tenacity(day: str, page: int, per_page: int = 20) -> dict:
    resp = requests.get(API_URL, params={"date": day, "page": page, "per_page": per_page}, timeout=5)
    if resp.status_code in {429, 500, 502, 503, 504}:
        raise RetryableHTTPError(f"HTTP {resp.status_code}")
    resp.raise_for_status()
    return resp.json()
