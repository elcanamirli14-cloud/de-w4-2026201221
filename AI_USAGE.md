# Süni İntellekt İstifadəsi (AI_USAGE.md)

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`)

* **Alət:** Gemini
* **Harada və necə istifadə olundu:**
  1. `extract.py` (retry, backoff, jitter, `Retry-After`), `transform.py` (Silver Parquet + Gold), `load.py` (`ON CONFLICT` upsert) və `dags/week4_2026201221.py` strukturunun qurulmasında.
  2. `src/extract_tenacity.py`, `src/log_summary.py`, `REPORT.md` və `DECISIONS.md` fayllarının tərtibində.
* **Yoxlama:** Bütün skriptlər öz Tələbə ID-m (`2026201221`, Şamaxı, 4 sensor) ilə lokal `mock_api_w4.py` serverində icra edilib və hesabat rəqəmləri `logs/pipeline.log` faylından çıxarılıb.
