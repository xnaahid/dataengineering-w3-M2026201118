-- Tapşırıq 5b: Hər ayın top-3 məşqi (DENSE_RANK + DuckDB QUALIFY)
-- Seçim əsası: eyni gəlirli məşqlər olduqda sıralamada boşluq buraxmamaq üçün DENSE_RANK seçilib.
WITH monthly_workout AS (
    SELECT
        d.year,
        d.month,
        w.item_id,
        w.title,
        w.category,
        COUNT(f.visit_id) AS visit_count,
        ROUND(SUM(f.revenue), 2) AS total_revenue
    FROM fact_visits f
    JOIN dim_date d    ON f.date_key = d.date_key
    JOIN dim_workout w ON f.workout_sk = w.workout_sk
    GROUP BY d.year, d.month, w.item_id, w.title, w.category
)
SELECT
    year,
    month,
    DENSE_RANK() OVER (
        PARTITION BY year, month
        ORDER BY total_revenue DESC
    ) AS rank_in_month,
    title,
    category,
    visit_count,
    total_revenue
FROM monthly_workout
QUALIFY rank_in_month <= 3
ORDER BY year, month, rank_in_month, title;
