"""Build SQLite Star-Schema Database, Load Clean CSVs, and Export 7 Query CSVs.

Steps performed:
    1. Creates SQLite database at data/clean/hotel_bookings.db using sql/schema.sql
       (enforcing PRIMARY KEY, FOREIGN KEY, and CHECK constraints).
    2. Loads the 6 cleaned CSV tables in dimension-first order.
    3. Executes all 7 business queries from sql/queries.sql and saves each
       result to reports/sql_results/<query_name>.csv.
"""

from pathlib import Path
import re
import sqlite3
import pandas as pd


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def parse_named_queries(sql_path: Path) -> list[tuple[str, str]]:
    """Split sql_path into (query_name, sql_statement) pairs."""
    text = sql_path.read_text(encoding="utf-8")
    pattern = re.compile(r"--\s*QUERY_NAME:\s*(\S+)\s*\n(.*?);", re.DOTALL)
    matches = pattern.findall(text)
    return [(name.strip(), stmt.strip()) for name, stmt in matches]


def main() -> None:
    """Build SQLite DB, load clean data, run 7 SQL queries, and export CSVs."""
    root = get_project_root()
    clean_dir = root / "data" / "clean"
    out_dir = root / "reports" / "sql_results"
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = clean_dir / "hotel_bookings.db"

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema_sql = (root / "sql" / "schema.sql").read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        # Load dimensions before fact table to satisfy foreign keys
        load_order = [
            "dim_hotel",
            "dim_guest",
            "dim_room_type",
            "dim_channel",
            "dim_date",
            "fact_bookings",
        ]
        for table in load_order:
            df = pd.read_csv(clean_dir / f"{table}.csv", keep_default_na=False)
            if table == "fact_bookings" and "cancellation_date" in df.columns:
                df["cancellation_date"] = df["cancellation_date"].replace("", None)
            df.to_sql(table, conn, if_exists="append", index=False)

        conn.commit()

        named_queries = parse_named_queries(root / "sql" / "queries.sql")
        print(f"Loaded {len(load_order)} tables into {db_path.name}. Running {len(named_queries)} queries:")
        for q_name, q_sql in named_queries:
            res_df = pd.read_sql_query(q_sql, conn)
            csv_path = out_dir / f"{q_name}.csv"
            res_df.to_csv(csv_path, index=False)
            print(f"  {q_name}.csv -> {len(res_df)} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
