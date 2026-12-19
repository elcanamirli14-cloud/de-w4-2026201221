import re
from pathlib import Path
import duckdb

lines = Path("logs/pipeline.log").read_text(encoding="utf-8").splitlines()
statuses = [int(m.group(1)) for l in lines if " | HTTP " in l and (m := re.search(r"status=(\d+)", l))]
waits = [float(m.group(1)) for l in lines if " | RETRY " in l and (m := re.search(r"wait_s=([0-9.]+)", l))]

print(f"Cəmi HTTP sorğu: {len(statuses)}")
print(f"Status 200: {statuses.count(200)} | 429: {statuses.count(429)} | 503: {statuses.count(503)}")
print(f"Təkrar cəhd (RETRY): {len(waits)} | Ən uzun gözləmə: {max(waits) if waits else 0:.2f} san")

with duckdb.connect("warehouse.duckdb") as con:
    print("gold_daily sətir sayı:", con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0])
    print("PM2.5 > 35 ən çox aşan sensor/gün (top 3):")
    print(con.execute(
        "SELECT sensor, day, avg_temp_c, max_pm25, pm25_exceed_hours "
        "FROM gold_daily ORDER BY pm25_exceed_hours DESC, max_pm25 DESC LIMIT 3"
    ).df().to_string(index=False))
