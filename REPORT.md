# Həftə 3 — Ulduz Sxemi və Analitik SQL Hesabatı

**Ad, soyad:** Nahid Xaliqverdizadə | **Tələbə ID:** M2026201118 | **Qrup:** M656a | **Tarix:** 20.12.2026

## 1. Domenin Təhlili
- **Domen:** `fitnes` (`üzv`, `məşq`, `ziyarət`)
- **Filiallar:** `Səbail`, `Xətai`, `Nərimanov`
- **Biznes prosesi:** Fitnes klubun üzvləri (`standart` və ya `premium` abunəlik planı ilə) Səbail, Xətai və Nərimanov filiallarında A, B, C, D kateqoriyalı məşqlərə qatılırlar. Hər ziyarət zamanı üzv, seçilən məşq, ziyarətin baş verdiyi filial, tarix və sessiya sayı (`quantity`) qeydə alınır. Üzvlər il ərzində əsas filiallarını və abunəlik planlarını dəyişə bilirlər.
- **Fakt cədvəlinin dənəvərliyi (Grain):** `fact_visits` cədvəlində hər bir sətir bir üzvün konkret tarixdə, konkret filialda etdiyi bir məşq ziyarəti hadisəsini (`visit_id`) ifadə edir.

## 2. Ulduz Sxemi və DDL
- **Əl ilə çəkilmiş sxem:** `star_schema_hand.jpg`
- **Kodla ER diaqramı:** `schema_er.mmd`
- **DDL faylı:** `schema.sql` (DuckDB: `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `CHECK (price > 0)`, `CHECK (quantity > 0)`, `CHECK (plan IN ('standart', 'premium'))`, `CHECK (valid_from <= valid_to)`).

## 3. Datanın Yüklənməsi (`load_data.py`)
Bütün yükləmə sorğuları SQLAlchemy ilə parametrli icra olunub; `dim_date` cədvəli data aralığına (`2026-01-01` → `2026-11-28`) uyğun olaraq DuckDB `range()` funksiyası ilə bir sorğuda doldurulub.

| Cədvəl | İlkin sətir sayı | SCD 2 sonrası |
| :--- | ---: | ---: |
| `dim_date` | 332 | 332 |
| `dim_branch` | 3 | 3 |
| `dim_member` | 800 | 839 |
| `dim_workout` | 300 | 300 |
| `fact_visits` | 25,000 | 25,000 |

## 4. SCD Type 2 (`apply_scd2.py`, `queries/04_scd2_top_member.sql`)
`fitnes_changes_2026201118.csv` faylındakı 48 sətirdən **39** real dəyişiklik tətbiq edilib, **9** eyni atributlu sətir keçilib (`dim_member`: 800 → 839 sətir). Ən çox dəyişiklik olan üzv **`üzv_50`** (`person_id = 50`, 3 versiya):

| member_sk | person_id | name | branch | plan | valid_from | valid_to | is_current |
| ---: | ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 50 | 50 | üzv_50 | Xətai | premium | 2026-01-01 | 2026-08-31 | False |
| 820 | 50 | üzv_50 | Səbail | standart | 2026-09-01 | 2026-09-30 | False |
| 826 | 50 | üzv_50 | Səbail | premium | 2026-10-01 | 9999-12-31 | True |

## 5. Analitik Sorğular (`queries/`)
- **5a — Filial üzrə aylıq ziyarət və gəlir (CTE):** `queries/05a_monthly_branch_revenue.sql`
  - İlk sətirlər: Yanvar 2026 — Səbail (`783` ziyarət, `41,201.32`), Xətai (`780`, `37,769.81`), Nərimanov (`746`, `36,078.40`).
- **5b — Hər ayın top-3 məşqi (`DENSE_RANK` + `QUALIFY`):** `queries/05b_monthly_top3_workouts.sql`
  - Yanvar 2026 top-3: 1) `məşq_71` (`1,571.94`), 2) `məşq_179` (`1,361.16`), 3) `məşq_157` (`1,300.84`).
- **5c — Filial üzrə aylıq artım faizi (`LAG`):** `queries/05c_monthly_branch_growth.sql`
  - Nərimanov nümunəsi: Fevral `+8.12%`, Mart `-10.77%`, Aprel `+9.01%`.
- **5d — Heç vaxt istifadə olunmamış məşqlər (anti-join):** `queries/05d_unused_workouts.sql`
  - Nəticə: **0 sətir** (300 məşq arasında 25,000 bərabər paylanmış ziyarət olduğundan bütün məşqlər istifadə olunub).
- **5e — Filial üzrə gəlir: SCD 2 vs SCD 1:** `queries/05e_scd2_vs_scd1_revenue.sql`

| branch_name | scd2_revenue | scd1_revenue | diff (SCD2 - SCD1) |
| :--- | ---: | ---: | ---: |
| Nərimanov | 418,795.08 | 416,105.69 | +2,689.39 |
| Səbail | 385,733.59 | 385,577.60 | +155.99 |
| Xətai | 439,614.66 | 442,460.04 | -2,845.38 |

- **5f — `EXPLAIN ANALYZE` indeks müqayisəsi:** `queries/05f_explain_analyze.sql`, `run_explain.py`
  - İndekssiz icra müddəti: `[run_explain.py nəticəsini yaz] ms`
  - İndeksli icra müddəti (`idx_fact_member`, `idx_member_person_curr`): `[run_explain.py nəticəsini yaz] ms`

## 6. SQL Injection Demosu (`sql_injection_demo.py`)
- Sətir birləşdirmə (`f"... WHERE b.branch_name = '{branch_input}'"`) ilə `"Səbail' OR '1'='1"` girişi göndərildikdə bütün 3 filialın məlumatı sızdı.
- Parametrli sorğu (`:branch_name`) tətbiq edildikdən sonra eyni zərərli giriş adi mətn kimi qəbul edildi və 0 sətir qaytararaq hücumu blokladı.

## 7. Maraqlı Məsləhətlər və Nəticə
- **Mermaid `erDiagram` (`schema_er.mmd`):** Sxemi kod kimi Git-də versiyalamağın komanda işində dəyişiklikləri izləməyi asanlaşdırdığını öyrəndim.
- **DuckDB `range()` ilə `dim_date`:** Python dövrü olmadan tək bir `INSERT ... SELECT` sorğusu ilə təqvim ölçüsünün sürətli və səhvsiz yaradıldığını gördüm.
- **DuckDB `QUALIFY`:** Pəncərə funksiyasının nəticəsini əlavə alt sorğu yazmadan birbaşa filtrləməyin SQL-i xeyli qısaldıb oxunaqlı etdiyini öyrəndim.
- **SCD 1 vs SCD 2 sualı:** Eyni hesabat ona görə fərqli rəqəm verir ki, SCD 2 ziyarəti üzvün *həmin tarixdəki* filialına, SCD 1 isə *cari* filialına yazır; maliyyə və audit rəhbəri üçün tarixi dəqiqliyi qoruyan **SCD 2**, cari müştəri portfelini planlayan marketinq/CRM rəhbəri üçün isə **SCD 1** uyğundur.
