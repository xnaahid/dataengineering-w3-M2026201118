-- Tapşırıq 4: Ən çox dəyişiklik (versiya) olan üzvün bütün SCD 2 tarixçəsi
WITH version_counts AS (
    SELECT
        person_id,
        COUNT(*) AS version_count
    FROM dim_member
    GROUP BY person_id
),
top_member AS (
    SELECT person_id
    FROM version_counts
    ORDER BY version_count DESC, person_id ASC
    LIMIT 1
)
SELECT
    dm.member_sk,
    dm.person_id,
    dm.name,
    dm.branch,
    dm.plan,
    dm.valid_from,
    dm.valid_to,
    dm.is_current
FROM dim_member dm
JOIN top_member tm ON dm.person_id = tm.person_id
ORDER BY dm.valid_from;
