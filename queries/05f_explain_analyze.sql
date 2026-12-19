-- Tapşırıq 5f: Ən yavaş sorğu (5e) üçün indeksdən əvvəl və sonra EXPLAIN ANALYZE

-- 1. İndeksləri yaratmaq üçün əmrlər (test skripti tərəfindən icra olunur):
-- CREATE INDEX idx_fact_member ON fact_visits(member_sk);
-- CREATE INDEX idx_member_person_curr ON dim_member(person_id, is_current);

EXPLAIN ANALYZE
WITH scd2_rev AS (
    SELECT dm.branch AS branch_name, ROUND(SUM(f.revenue), 2) AS scd2_revenue
    FROM fact_visits f
    JOIN dim_member dm ON f.member_sk = dm.member_sk
    GROUP BY dm.branch
),
scd1_rev AS (
    SELECT dm_curr.branch AS branch_name, ROUND(SUM(f.revenue), 2) AS scd1_revenue
    FROM fact_visits f
    JOIN dim_member dm_hist ON f.member_sk = dm_hist.member_sk
    JOIN dim_member dm_curr
      ON dm_hist.person_id = dm_curr.person_id
     AND dm_curr.is_current = TRUE
    GROUP BY dm_curr.branch
)
SELECT
    s2.branch_name,
    s2.scd2_revenue,
    s1.scd1_revenue,
    ROUND(s2.scd2_revenue - s1.scd1_revenue, 2) AS diff_scd2_minus_scd1
FROM scd2_rev s2
JOIN scd1_rev s1 ON s2.branch_name = s1.branch_name
ORDER BY s2.branch_name;
