"""Temporary read-only SQLite inspection for Phase 1 analysis."""
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "dataset"
DBS = [
    "ads.sqlite",
    "case_scopes.sqlite",
    "delivery_report.sqlite",
    "outcome_reports.sqlite",
    "secondary_reports.sqlite",
    "ad_limits.sqlite",
    "ab_tests.sqlite",
    "video_segment_metrics.sqlite",
]


def inspect_db(name: str) -> None:
    path = root / name
    uri = f"file:{path.as_posix()}?mode=ro"
    print("=" * 80)
    print(f"DB: {name} exists={path.exists()} size={path.stat().st_size if path.exists() else 0}")
    if not path.exists():
        return
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    tables = [
        r[0]
        for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
    ]
    print(f"tables: {tables}")
    for table in tables:
        print("-" * 40)
        print(f"TABLE: {table}")
        info = list(cur.execute(f"PRAGMA table_info('{table}')"))
        print("columns:")
        for col in info:
            # cid, name, type, notnull, dflt_value, pk
            print(
                f"  {col[1]} type={col[2] or 'ANY'} notnull={col[3]} pk={col[5]} default={col[4]}"
            )
        fks = list(cur.execute(f"PRAGMA foreign_key_list('{table}')"))
        if fks:
            print("foreign_keys:")
            for fk in fks:
                print(f"  {fk}")
        else:
            print("foreign_keys: none declared")
        count = cur.execute(f"SELECT COUNT(*) FROM '{table}'").fetchone()[0]
        print(f"row_count: {count}")
        # null counts
        col_names = [c[1] for c in info]
        nulls = {}
        for c in col_names:
            n = cur.execute(
                f'SELECT COUNT(*) FROM "{table}" WHERE "{c}" IS NULL OR CAST("{c}" AS TEXT) = \'\''
            ).fetchone()[0]
            if n:
                nulls[c] = n
        print(f"null_or_empty: {nulls or 'none'}")
        # sample rows
        rows = cur.execute(f'SELECT * FROM "{table}" LIMIT 2').fetchall()
        for i, row in enumerate(rows):
            print(f"SAMPLE_{i}:")
            for k in row.keys():
                v = row[k]
                s = repr(v)
                if len(s) > 180:
                    s = s[:180] + "..."
                print(f"  {k}: {s}")
        # date-like columns distinct sample
        dateish = [
            c
            for c in col_names
            if any(x in c.lower() for x in ("date", "time", "as_of", "window", "start", "end", "deadline"))
        ]
        if dateish:
            print(f"dateish_columns: {dateish}")
            for c in dateish:
                samples = [
                    r[0]
                    for r in cur.execute(
                        f'SELECT DISTINCT "{c}" FROM "{table}" ORDER BY 1 LIMIT 5'
                    )
                ]
                print(f"  {c} samples: {samples}")
    con.close()


def main() -> None:
    for db in DBS:
        inspect_db(db)


if __name__ == "__main__":
    main()
