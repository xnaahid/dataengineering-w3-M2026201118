-- Tapşırıq 5a: Filial üzrə aylıq hadisə (ziyarət) sayı və gəlir (CTE ilə)
WITH monthly_branch AS (
    SELECT
        d.year,
        d.month,
        b.branch_name,
        COUNT(f.visit_id) AS visit_count,
        ROUND(SUM(f.revenue), 2) AS total_revenue
    FROM fact_visits f
    JOIN dim_date d   ON f.date_key = d.date_key
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    GROUP BY d.year, d.month, b.branch_name
)
SELECT
    year,
    month,
    branch_name,
    visit_count,
    total_revenue
FROM monthly_branch
ORDER BY year, month, total_revenue DESC;
