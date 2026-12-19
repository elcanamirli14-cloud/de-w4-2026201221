# Qərar Jurnalı (DECISIONS.md)

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`)

## Qərar 1: Retry sayı və gecikmə strategiyası
* **Seçilən:** `MAX_RETRIES = 6`, `timeout = 5 san`, `429` zamanı `Retry-After` başlığı + jitter, `503` zamanı eksponensial backoff (`0.5 * 2^attempt`) + jitter (`0.05–0.5 san`).
* **Rədd edilən:** Sabit 2 saniyə gözləmə və sonsuz retry döngüsü.
* **Səbəb:** `FAIL = 0.16` olduqda 6 təkrar cəhdlə sorğunun uğursuz bitmə ehtimalı təxminən `0.16^7` (~0.0003%) səviyyəsinə düşür; jitter isə klientlərin eyni anda serverə yük salmasının qarşısını alır.

## Qərar 2: İdempotentlik üsulu
* **Seçilən:** DuckDB `gold_daily` cədvəlində `(sensor, day)` açarı üzrə `ON CONFLICT ... DO UPDATE` (upsert).
* **Rədd edilən:** Adi `INSERT INTO` və ya bütün cədvəli `DROP/TRUNCATE` edib yenidən yazmaq.
* **Səbəb:** Adi `INSERT` təkrar icrada dublikat və ya xəta yaradır; tam cədvəli silmək isə tarixi backfill datasına təhlükə yaradır. Upsert yalnız həmin `(sensor, day)` sətrini təhlükəsiz yeniləyir.

## Qərar 3: Silver qatının partisiyalanması
* **Seçilən:** Hive üslubunda tarixə görə partisiyalama: `silver/date=<YYYY-MM-DD>/readings.parquet`.
* **Rədd edilən:** Bütün günləri tək bir böyük `readings.parquet` faylında saxlamaq.
* **Səbəb:** Bir günü yenidən işlədərkən (backfill/re-run) yalnız həmin günün qovluğu yenilənir və tarix üzrə oxumalar zamanı digər günlər taranmır.
