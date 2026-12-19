import logging, sys
from pathlib import Path
import duckdb, pandas as pd

DB_PATH = Path("warehouse.duckdb")
LOG_PATH = Path("logs/pipeline.log")

def get_logger():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("w4_load")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        for h in (logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()):
            h.setFormatter(fmt); log.addHandler(h)
    return log

def init_db(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS gold_daily (
            sensor VARCHAR NOT NULL,
            day DATE NOT NULL,
            city VARCHAR NOT NULL,
            avg_temp_c DOUBLE NOT NULL,
            max_pm25 DOUBLE NOT NULL,
            pm25_exceed_hours INTEGER NOT NULL,
            PRIMARY KEY (sensor, day)
        )
    """)

def load_day(day: str) -> int:
    log = get_logger()
    df = pd.read_parquet(Path("silver") / f"date={day}" / "gold.parquet")
    with duckdb.connect(str(DB_PATH)) as con:
        init_db(con)
        for r in df.itertuples(index=False):
            con.execute("""
                INSERT INTO gold_daily (sensor, day, city, avg_temp_c, max_pm25, pm25_exceed_hours)
                VALUES (?, CAST(? AS DATE), ?, ?, ?, ?)
                ON CONFLICT (sensor, day) DO UPDATE SET
                    city = EXCLUDED.city,
                    avg_temp_c = EXCLUDED.avg_temp_c,
                    max_pm25 = EXCLUDED.max_pm25,
                    pm25_exceed_hours = EXCLUDED.pm25_exceed_hours
            """, [str(r.sensor), str(r.day), str(r.city), float(r.avg_temp_c), float(r.max_pm25), int(r.pm25_exceed_hours)])
        cnt = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    log.info("UPSERT_DONE date=%s rows=%d total_rows=%d", day, len(df), cnt)
    return cnt

if __name__ == "__main__":
    load_day(sys.argv[1] if len(sys.argv) > 1 else "2026-11-03")
