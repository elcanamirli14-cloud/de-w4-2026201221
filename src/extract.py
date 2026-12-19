import json, logging, random, sys, time
from pathlib import Path
import requests

API_URL = "http://localhost:8000/v1/readings"
LOG_PATH = Path("logs/pipeline.log")
TIMEOUT = 5
MAX_RETRIES = 6
BASE_DELAY = 0.5
RETRYABLE = {429, 500, 502, 503, 504}

def get_logger() -> logging.Logger:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("w4_pipeline")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        for h in (logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()):
            h.setFormatter(fmt)
            log.addHandler(h)
    return log

def request_with_retry(day: str, page: int, per_page: int, log: logging.Logger) -> dict:
    for attempt in range(MAX_RETRIES + 1):
        try:
            resp = requests.get(
                API_URL,
                params={"date": day, "page": page, "per_page": per_page},
                timeout=TIMEOUT,
            )
            log.info("HTTP date=%s page=%d attempt=%d status=%d", day, page, attempt + 1, resp.status_code)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code not in RETRYABLE:
                resp.raise_for_status()
            if attempt == MAX_RETRIES:
                raise RuntimeError(f"Max retries exceeded: date={day} page={page} status={resp.status_code}")
            jitter = random.uniform(0.05, 0.5)
            if resp.status_code == 429:
                wait_s = float(resp.headers.get("Retry-After", "2")) + jitter
            else:
                wait_s = min(16.0, BASE_DELAY * (2 ** attempt)) + jitter
            log.warning("RETRY date=%s page=%d status=%d wait_s=%.2f", day, page, resp.status_code, wait_s)
            time.sleep(wait_s)
        except requests.RequestException as exc:
            log.warning("HTTP_ERR date=%s page=%d attempt=%d err=%s", day, page, attempt + 1, exc)
            if attempt == MAX_RETRIES:
                raise
            wait_s = min(16.0, BASE_DELAY * (2 ** attempt)) + random.uniform(0.05, 0.5)
            log.warning("RETRY date=%s page=%d status=ERR wait_s=%.2f", day, page, wait_s)
            time.sleep(wait_s)

def fetch_pages(day: str, per_page: int, log: logging.Logger):
    page = 1
    while True:
        payload = request_with_retry(day, page, per_page, log)
        if not payload.get("items"):
            break
        yield page, payload
        page += 1

def extract_day(day: str, per_page: int = 20) -> int:
    log = get_logger()
    out_dir = Path("bronze") / day
    out_dir.mkdir(parents=True, exist_ok=True)
    pages = records = 0
    for page, payload in fetch_pages(day, per_page, log):
        (out_dir / f"page_{page}.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
        pages += 1
        records += len(payload["items"])
    log.info("EXTRACT_DONE date=%s pages=%d records=%d", day, pages, records)
    return records

if __name__ == "__main__":
    extract_day(sys.argv[1] if len(sys.argv) > 1 else "2026-11-03")
