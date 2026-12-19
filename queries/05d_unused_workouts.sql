-- Tapşırıq 5d: Heç vaxt istifadə olunmamış məşqlər (anti-join)
SELECT
    w.workout_sk,
    w.item_id,
    w.title,
    w.category,
    w.price
FROM dim_workout w
LEFT JOIN fact_visits f ON w.workout_sk = f.workout_sk
WHERE f.workout_sk IS NULL
ORDER BY w.item_id;
