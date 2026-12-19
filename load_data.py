from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

DB_PATH = "fitness_dw.duckdb"
DATA_DIR = Path("data")
SID = "2026201118"
DOMAIN = "fitnes"


def main():
    engine = create_engine(f"duckdb:///{DB_PATH}")

    # CSV fayllarını oxuyuruq
    people_df = pd.read_csv(DATA_DIR / f"{DOMAIN}_people_{SID}.csv")
    items_df = pd.read_csv(DATA_DIR / f"{DOMAIN}_items_{SID}.csv")
    events_df = pd.read_csv(DATA_DIR / f"{DOMAIN}_events_{SID}.csv")

    # Data aralığını events cədvəlindən hesablayırıq
    min_date = pd.to_datetime(events_df["event_date"]).min().date()
    max_date = pd.to_datetime(events_df["event_date"]).max().date()
    end_exclusive = max_date + timedelta(days=1)

    with engine.begin() as conn:
        # 1. Cədvəlləri schema.sql ilə sıfırdan yaradırıq
        schema_sql = Path("schema.sql").read_text(encoding="utf-8")
        for stmt in schema_sql.split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))

        # 2. dim_date — bir parametrli INSERT ... SELECT (DuckDB range)
        conn.execute(
            text("""
                INSERT INTO dim_date (
                    date_key, full_date, year, quarter, month,
                    month_name, day, day_of_week, is_weekend
                )
                SELECT
                    CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key,
                    CAST(d AS DATE) AS full_date,
                    CAST(EXTRACT(YEAR FROM d) AS INTEGER) AS year,
                    CAST(EXTRACT(QUARTER FROM d) AS INTEGER) AS quarter,
                    CAST(EXTRACT(MONTH FROM d) AS INTEGER) AS month,
                    strftime(d, '%B') AS month_name,
                    CAST(EXTRACT(DAY FROM d) AS INTEGER) AS day,
                    CAST(EXTRACT(DOW FROM d) AS INTEGER) AS day_of_week,
                    EXTRACT(DOW FROM d) IN (0, 6) AS is_weekend
                FROM range(
                    CAST(:start_date AS DATE),
                    CAST(:end_date AS DATE),
                    INTERVAL 1 DAY
                ) AS t(d)
            """),
            {"start_date": min_date.isoformat(), "end_date": end_exclusive.isoformat()},
        )

        # 3. dim_branch — unikal filiallar
        branches = sorted(set(people_df["branch"]).union(set(events_df["branch"])))
        branch_rows = [
            {"branch_sk": idx, "branch_name": b}
            for idx, b in enumerate(branches, start=1)
        ]
        conn.execute(
            text("INSERT INTO dim_branch (branch_sk, branch_name) VALUES (:branch_sk, :branch_name)"),
            branch_rows,
        )
        branch_map = {r["branch_name"]: r["branch_sk"] for r in branch_rows}

        # 4. dim_member — ilkin versiya (SCD Type 2 üçün başlanğıc hal)
        member_rows = [
            {
                "member_sk": int(row.person_id),
                "person_id": int(row.person_id),
                "name": str(row.name),
                "branch": str(row.branch),
                "plan": str(row.plan),
                "valid_from": date(2026, 1, 1).isoformat(),
                "valid_to": date(9999, 12, 31).isoformat(),
                "is_current": True,
            }
            for row in people_df.itertuples(index=False)
        ]
        conn.execute(
            text("""
                INSERT INTO dim_member (
                    member_sk, person_id, name, branch, plan,
                    valid_from, valid_to, is_current
                )
                VALUES (
                    :member_sk, :person_id, :name, :branch, :plan,
                    CAST(:valid_from AS DATE), CAST(:valid_to AS DATE), :is_current
                )
            """),
            member_rows,
        )

        # 5. dim_workout
        workout_rows = [
            {
                "workout_sk": int(row.item_id),
                "item_id": int(row.item_id),
                "title": str(row.title),
                "category": str(row.category),
                "price": float(row.price),
            }
            for row in items_df.itertuples(index=False)
        ]
        conn.execute(
            text("""
                INSERT INTO dim_workout (workout_sk, item_id, title, category, price)
                VALUES (:workout_sk, :item_id, :title, :category, :price)
            """),
            workout_rows,
        )
        price_map = {int(row.item_id): float(row.price) for row in items_df.itertuples(index=False)}

        # 6. fact_visits (25,000 sətir — batch ilə parametrli yükləmə)
        fact_rows = []
        for row in events_df.itertuples(index=False):
            unit_price = price_map[int(row.item_id)]
            qty = int(row.quantity)
            date_key = int(str(row.event_date).replace("-", ""))
            fact_rows.append(
                {
                    "visit_id": int(row.event_id),
                    "date_key": date_key,
                    "member_sk": int(row.person_id),
                    "workout_sk": int(row.item_id),
                    "branch_sk": branch_map[str(row.branch)],
                    "quantity": qty,
                    "unit_price": unit_price,
                    "revenue": round(unit_price * qty, 2),
                }
            )

        batch_size = 5000
        insert_fact_sql = text("""
            INSERT INTO fact_visits (
                visit_id, date_key, member_sk, workout_sk, branch_sk,
                quantity, unit_price, revenue
            )
            VALUES (
                :visit_id, :date_key, :member_sk, :workout_sk, :branch_sk,
                :quantity, :unit_price, :revenue
            )
        """)
        for i in range(0, len(fact_rows), batch_size):
            conn.execute(insert_fact_sql, fact_rows[i : i + batch_size])

        # Sətir saylarını çap edirik
        print(f"dim_date aralığı: {min_date} -> {max_date}")
        print("\nCədvəllərdəki sətir sayları:")
        for tbl in ["dim_date", "dim_branch", "dim_member", "dim_workout", "fact_visits"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"  {tbl:<14}: {cnt}")


if __name__ == "__main__":
    main()
