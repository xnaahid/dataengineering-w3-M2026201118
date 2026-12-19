import time
from pathlib import Path
import duckdb

con = duckdb.connect("fitness_dw.duckdb")
sql = Path("queries/05f_explain_analyze.sql").read_text(encoding="utf-8")

# Təmiz başlanğıc üçün varsa köhnə indeksləri silirik
con.execute("DROP INDEX IF EXISTS idx_fact_member;")
con.execute("DROP INDEX IF EXISTS idx_member_person_curr;")

print("=== İNDEKSDƏN ƏVVƏL (EXPLAIN ANALYZE) ===")
t0 = time.perf_counter()
plan_before = con.execute(sql).fetchall()
t1 = time.perf_counter()
for row in plan_before:
    print(row[1])
print(f"Vaxt (indekssiz): {(t1 - t0) * 1000:.2f} ms\n")

# İndeksləri yaradırıq
con.execute("CREATE INDEX idx_fact_member ON fact_visits(member_sk);")
con.execute("CREATE INDEX idx_member_person_curr ON dim_member(person_id, is_current);")

print("=== İNDEKSDƏN SONRA (EXPLAIN ANALYZE) ===")
t2 = time.perf_counter()
plan_after = con.execute(sql).fetchall()
t3 = time.perf_counter()
for row in plan_after:
    print(row[1])
print(f"Vaxt (indeksli): {(t3 - t2) * 1000:.2f} ms")
