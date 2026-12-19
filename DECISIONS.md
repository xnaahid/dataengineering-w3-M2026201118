# Qərar Jurnalı (DECISIONS.md)

**Tələbə:** Nahid Xaliqverdizadə | **ID:** M2026201118 | **Qrup:** M656a | **Domen:** Fitnes Klub

## Qərar 1: Fakt cədvəlinin dənəvərliyi (Grain)
- **Seçilən qərar:** `fact_visits` cədvəlində hər sətir bir üzvün konkret tarixdə və konkret filialda etdiyi **tək bir ziyarət hadisəsini (`visit_id`)** saxlayır.
- **Rədd edilən alternativ:** Günlük və ya aylıq aqreqat fakt cədvəli (filial + ay səviyyəsində cəmlənmiş cədvəl).
- **Səbəb:** Atomar (ən xırda) dənəvərlik həm aylıq/filial hesabatlarına, həm top-3 məşq reytinqinə, həm də SCD Type 2 tarixi üzv analizinə imkan verir. Aqreqat cədvəl seçilsəydi, konkret məşq və ya üzv səviyyəsində sonradan təhlil aparmaq mümkün olmazdı.

## Qərar 2: Surroqat açarların (`_sk`) istifadəsi
- **Seçilən qərar:** Bütün ölçü cədvəllərində (`dim_member.member_sk`, `dim_workout.workout_sk`, `dim_branch.branch_sk`) müstəqil tam ədədli surroqat açarlar tətbiq edilib; biznes açarları (`person_id`, `item_id`, `branch_name`) ayrıca atribut kimi saxlanılıb.
- **Rədd edilən alternativ:** OLTP-dən gələn təbii açarların (`person_id`, `branch_name`) birbaşa `PRIMARY KEY` kimi istifadəsi.
- **Səbəb:** SCD Type 2 tətbiq edildikdə eyni `person_id` üçün `dim_member` cədvəlində bir neçə tarixi sətir yaranır (məsələn, `üzv_50` üçün 3 sətir). Təbii açar unikal qala bilmədiyindən surroqat açar (`member_sk`) məcburidir və fakt cədvəli ilə tarixi dəqiq birləşdirməni təmin edir.

## Qərar 3: Üzv ölçüsü üçün SCD növü
- **Seçilən qərar:** `dim_member` cədvəlində `valid_from`, `valid_to` və `is_current` sütunları ilə **SCD Type 2** tətbiq edilib; dəyişiklik zamanı atributlar eynidirsə (no-op) yeni versiya yaradılmır.
- **Rədd edilən alternativ:** SCD Type 1 (köhnə dəyərin üstünə yazmaq) və ya SCD Type 3 (yalnız əvvəlki filial sütunu saxlamaq).
- **Səbəb:** SCD Type 1 tarixi itirir və keçmiş ayların gəlirini səhvən üzvün cari filialına yazır. SCD Type 3 isə 2-dən çox dəyişikliyi (`üzv_50`-də olduğu kimi 3 versiyanı) saxlaya bilmir. SCD Type 2 tam tarixçəni qoruyur və həm tarixi, həm də cari görünüşdə hesabat almağa imkan verir.

## Qərar 4: Top-3 sıralamada `DENSE_RANK()` seçimi
- **Seçilən qərar:** Hər ayın top-3 məşqini tapmaq üçün `DENSE_RANK()` (DuckDB `QUALIFY` ilə) istifadə olunub.
- **Rədd edilən alternativ:** `RANK()` və ya `ROW_NUMBER()`.
- **Səbəb:** Eyni gəlirli iki məşq olduqda `ROW_NUMBER()` onlardan birini təsadüfi kəsir, `RANK()` isə növbəti sırada boşluq buraxır (1, 1, 3). `DENSE_RANK()` ardıcıl sıralama (1, 1, 2, 3) saxlayaraq bütün top-3 səviyyələrini ədalətli göstərir.
