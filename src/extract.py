import json, logging, sys
from pathlib import Path
import requests

API_URL = "http://localhost:8000/v1/readings"
LOG_PATH = Path("logs/pipeline.log")
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()],
)

def fetch_pages(day: str, per_page: int = 20):
    page = 1
    while True:
        resp = requests.get(
            API_URL,
            params={"date": day, "page": page, "per_page": per_page},
            timeout=10,
        )
        logging.info("date=%s page=%d status=%d", day, page, resp.status_code)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("items"):
            break
        yield page, payload
        page += 1

def extract_day(day: str, per_page: int = 20) -> int:
    out_dir = Path("bronze") / day
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for page, payload in fetch_pages(day, per_page):
        (out_dir / f"page_{page}.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
        total += len(payload["items"])
    logging.info("EXTRACT_DONE date=%s records=%d", day, total)
    return total

if __name__ == "__main__":
    extract_day(sys.argv[1] if len(sys.argv) > 1 else "2026-11-03")
