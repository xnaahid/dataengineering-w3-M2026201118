from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

DB_PATH = "fitness_dw.duckdb"
CHANGES_CSV = Path("data/fitnes_changes_2026201118.csv")


def main():
    engine = create_engine(f"duckdb:///{DB_PATH}")
    changes_df = pd.read_csv(CHANGES_CSV)
    changes_df["changed_at"] = pd.to_datetime(changes_df["changed_at"]).dt.date
    changes_df = changes_df.sort_values(["changed_at", "person_id"]).reset_index(drop=True)

    applied = 0
    skipped_same = 0

    with engine.begin() as conn:
        next_sk = conn.execute(text("SELECT COALESCE(MAX(member_sk), 0) + 1 FROM dim_member")).scalar()

        for row in changes_df.itertuples(index=False):
            pid = int(row.person_id)
            new_branch = str(row.new_branch)
            new_plan = str(row.new_plan)
            changed_at = row.changed_at

            current = conn.execute(
                text("""
                    SELECT member_sk, name, branch, plan, valid_from
                    FROM dim_member
                    WHERE person_id = :pid AND is_current = TRUE
                """),
                {"pid": pid},
            ).mappings().first()

            if current is None:
                continue

            # Eyni filial və eyni plan gəlibsə yeni versiya açmırıq (no-op)
            if current["branch"] == new_branch and current["plan"] == new_plan:
                skipped_same += 1
                continue

            prev_day = changed_at - timedelta(days=1)

            # 1. Köhnə versiyanı bağlayırıq
            conn.execute(
                text("""
                    UPDATE dim_member
                    SET valid_to = CAST(:prev_day AS DATE),
                        is_current = FALSE
                    WHERE member_sk = :old_sk
                """),
                {"prev_day": prev_day.isoformat(), "old_sk": int(current["member_sk"])},
            )

            # 2. Yeni versiyanı əlavə edirik
            conn.execute(
                text("""
                    INSERT INTO dim_member (
                        member_sk, person_id, name, branch, plan,
                        valid_from, valid_to, is_current
                    )
                    VALUES (
                        :member_sk, :person_id, :name, :branch, :plan,
                        CAST(:valid_from AS DATE), CAST(:valid_to AS DATE), TRUE
                    )
                """),
                {
                    "member_sk": int(next_sk),
                    "person_id": pid,
                    "name": current["name"],
                    "branch": new_branch,
                    "plan": new_plan,
                    "valid_from": changed_at.isoformat(),
                    "valid_to": date(9999, 12, 31).isoformat(),
                },
            )
            next_sk += 1
            applied += 1

        # 3. fact_visits.member_sk sütununu ziyarət tarixində aktiv olan versiyaya bağlayırıq
        conn.execute(
            text("""
                UPDATE fact_visits AS f
                SET member_sk = (
                    SELECT dm.member_sk
                    FROM dim_date d
                    JOIN dim_member orig ON orig.member_sk = f.member_sk
                    JOIN dim_member dm
                      ON dm.person_id = orig.person_id
                     AND d.full_date BETWEEN dm.valid_from AND dm.valid_to
                    WHERE d.date_key = f.date_key
                    LIMIT 1
                )
            """)
        )

        total_members = conn.execute(text("SELECT COUNT(*) FROM dim_member")).scalar()
        print(f"Tətbiq edilən SCD 2 dəyişikliyi : {applied}")
        print(f"Eyni olduğu üçün keçilən        : {skipped_same}")
        print(f"dim_member yeni sətir sayı      : {total_members}")


if __name__ == "__main__":
    main()
