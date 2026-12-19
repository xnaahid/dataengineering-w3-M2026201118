-- Tapşırıq 5c: Filial üzrə aylıq gəlir artım faizi (LAG ilə)
WITH monthly_rev AS (
    SELECT
        d.year,
        d.month,
        b.branch_name,
        ROUND(SUM(f.revenue), 2) AS total_revenue
    FROM fact_visits f
    JOIN dim_date d   ON f.date_key = d.date_key
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    GROUP BY d.year, d.month, b.branch_name
),
with_prev AS (
    SELECT
        year,
        month,
        branch_name,
        total_revenue,
        LAG(total_revenue) OVER (
            PARTITION BY branch_name
            ORDER BY year, month
        ) AS prev_month_revenue
    FROM monthly_rev
)
SELECT
    year,
    month,
    branch_name,
    total_revenue,
    prev_month_revenue,
    ROUND(
        (total_revenue - prev_month_revenue) * 100.0 / NULLIF(prev_month_revenue, 0),
        2
    ) AS growth_pct
FROM with_prev
ORDER BY branch_name, year, month;
