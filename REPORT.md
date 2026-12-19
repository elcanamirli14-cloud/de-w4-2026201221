# Həftə 4 — Hesabat: Etibarsız API-dən İdempotent Pipeline

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`) | **Qrup:** M656a
**Fərdi API:** Şəhər = `Şamaxı` | Sensor sayı = `4` (`S37-1`..`S37-4`) | Xəta ehtimalı (`FAIL`) = `0.16`

## 1. API Kəşfi
* `per_page=20` ilə bir günün datası `4 × 24 = 96` qeyddir → **5 dolu səhifə** (6-cı səhifə boş `[]` qayıdır).
* Müşahidə olunan HTTP status kodları: `200 OK`, `429` (`Retry-After: 2` başlığı ilə) və `503`.

## 2. Log Statistikası (`logs/pipeline.log`)
* **Cəmi HTTP sorğu:** `55` (`200`: `48`, `429`: `1`, `503`: `6`)
* **Təkrar cəhd (`RETRY`):** `7`
* **Ən uzun gözləmə:** `2.09 san` (`2026-11-05`, `page=3`, `429` — `Retry-After: 2` + jitter)
* **İdempotentlik sübutu:** `2026-11-03` tarixi `ON CONFLICT (sensor, day)` upsert ilə 2 dəfə ardıcıl yükləndi; hər iki halda `COUNT(*) = 4` qaldı.
* **Backfill (`2026-11-01` – `2026-11-07`):** `gold_daily` cədvəlində cəmi `28` sətir (`7 gün × 4 sensor`).

## 3. Gold Cədvəli — PM2.5 > 35 Həddini Ən Çox Aşan Sensor/Gün
| Sensor | Gün | Orta temp (°C) | Maks. PM2.5 | PM2.5 > 35 saat sayı |
| :--- | :---: | :---: | :---: | :---: |
| **`S37-3`** | **`2026-11-04`** | `11.20` | `50.4` | **`10`** |
| `S37-4` | `2026-11-02` | `9.27` | `55.3` | `7` |
| `S37-3` | `2026-11-03` | `12.02` | `54.4` | `7` |

## 4. Sınanmış Peşəkar Məsləhətlər
1. **`curl -i` ilə başlıqların yoxlanması:** `HTTP/1.0 200` və `429` cavabındakı `Retry-After: 2` başlığını Python yazmadan terminalda görmək API davranışını anlamağı sürətləndirdi.
2. **`mock_api_w4.py` kod analizi:** `FAIL = 0.15 + (SID % 10)/100` düsturu ilə öz ID-mdə xəta tezliyinin `16%` olduğunu (`FAIL/3` qədər `429`, qalanı `503`) öyrəndim.
3. **`tenacity` müqayisəsi (`src/extract_tenacity.py`):** Dekorator kodu xeyli qısaldır; öz retry döngümdə isə `Retry-After` başlığına birbaşa hörmət etmək daha sadə idi.
4. **Jitter məntiqi:** Minlərlə klient eyni anda "2 saniyə gözlə" desə, serverdə sinxron trafik sıçrayışı (thundering herd) yaranır; təsadüfi jitter bu sorğuları zamana yayır.
