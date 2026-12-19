from sqlalchemy import create_engine, text

DB_PATH = "fitness_dw.duckdb"


def search_branch_vulnerable(conn, branch_input: str):
    """ZƏİF VERSİYA: sətir birləşdirmə (string concatenation) — SQL injection-a açıqdır!"""
    raw_sql = (
        "SELECT b.branch_name, COUNT(f.visit_id) AS visit_count, "
        "ROUND(SUM(f.revenue), 2) AS total_revenue "
        "FROM fact_visits f "
        "JOIN dim_branch b ON f.branch_sk = b.branch_sk "
        f"WHERE b.branch_name = '{branch_input}' "
        "GROUP BY b.branch_name "
        "ORDER BY b.branch_name"
    )
    return conn.execute(text(raw_sql)).fetchall()


def search_branch_safe(conn, branch_input: str):
    """TƏHLÜKƏSİZ VERSİYA: parametrli sorğu (bound parameter) — SQL injection işləmir."""
    safe_sql = text(
        "SELECT b.branch_name, COUNT(f.visit_id) AS visit_count, "
        "ROUND(SUM(f.revenue), 2) AS total_revenue "
        "FROM fact_visits f "
        "JOIN dim_branch b ON f.branch_sk = b.branch_sk "
        "WHERE b.branch_name = :branch_name "
        "GROUP BY b.branch_name "
        "ORDER BY b.branch_name"
    )
    return conn.execute(safe_sql, {"branch_name": branch_input}).fetchall()


def main():
    engine = create_engine(f"duckdb:///{DB_PATH}")
    normal_input = "Səbail"
    malicious_input = "Səbail' OR '1'='1"

    with engine.connect() as conn:
        print(f"1) Normal giriş: {normal_input!r}")
        print("   Zəif funksiya      :", search_branch_vulnerable(conn, normal_input))
        print("   Təhlükəsiz funksiya:", search_branch_safe(conn, normal_input))

        print(f"\n2) SQL Injection girişi: {malicious_input!r}")
        print("   Zəif funksiya (BÜTÜN filiallar sızdı!):", search_branch_vulnerable(conn, malicious_input))
        print("   Təhlükəsiz funksiya (Bloklandı, 0 sətir):", search_branch_safe(conn, malicious_input))


if __name__ == "__main__":
    main()
