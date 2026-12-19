import datetime as dt
from extract import extract_day
from transform import transform_day
from load import load_day

start = dt.date(2026, 11, 1)
for i in range(7):
    day = (start + dt.timedelta(days=i)).isoformat()
    extract_day(day)
    transform_day(day)
    total = load_day(day)
    print(f"BACKFILL OK: {day} -> gold_daily total_rows={total}")
