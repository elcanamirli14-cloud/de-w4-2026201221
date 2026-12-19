import json, logging, sys
from pathlib import Path
import pandas as pd

LOG_PATH = Path("logs/pipeline.log")

def get_logger():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("w4_transform")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        for h in (logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()):
            h.setFormatter(fmt); log.addHandler(h)
    return log

def transform_day(day: str):
    log = get_logger()
    files = sorted((Path("bronze") / day).glob("page_*.json"), key=lambda p: int(p.stem.split("_")[1]))
    if not files:
        raise FileNotFoundError(f"Bronze tapılmadı: {day}")
    rows = [item for fp in files for item in json.loads(fp.read_text(encoding="utf-8")).get("items", [])]
    df = pd.DataFrame(rows)
    df["sensor"], df["city"] = df["sensor"].astype("string"), df["city"].astype("string")
    df["ts"] = pd.to_datetime(df["ts"])
    df["day"] = df["ts"].dt.date
    df["temp_c"], df["pm25"] = df["temp_c"].astype("float64"), df["pm25"].astype("float64")
    out = Path("silver") / f"date={day}"; out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "readings.parquet", index=False)
    gold = df.groupby(["sensor", "day", "city"], as_index=False).agg(
        avg_temp_c=("temp_c", "mean"), max_pm25=("pm25", "max"),
        pm25_exceed_hours=("pm25", lambda s: int((s > 35).sum())))
    gold["avg_temp_c"], gold["max_pm25"] = gold["avg_temp_c"].round(2), gold["max_pm25"].round(2)
    gold.to_parquet(out / "gold.parquet", index=False)
    log.info("TRANSFORM_DONE date=%s silver_rows=%d gold_rows=%d", day, len(df), len(gold))

if __name__ == "__main__":
    transform_day(sys.argv[1] if len(sys.argv) > 1 else "2026-11-03")
