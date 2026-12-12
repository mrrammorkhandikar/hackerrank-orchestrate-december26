"""Extra read-only SQLite probes for Phase 1."""
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "dataset"


def q(db: str, sql: str):
    uri = f"file:{(root / db).as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    rows = con.execute(sql).fetchall()
    con.close()
    return rows


def main() -> None:
    print("outcome stages", q("outcome_reports.sqlite", "SELECT stage, COUNT(*) FROM outcome_reports GROUP BY stage"))
    print(
        "outcome event top",
        q(
            "outcome_reports.sqlite",
            "SELECT event, COUNT(*) c FROM outcome_reports GROUP BY event ORDER BY c DESC LIMIT 15",
        ),
    )
    print(
        "secondary metrics",
        q(
            "secondary_reports.sqlite",
            "SELECT metric, COUNT(*) c FROM secondary_reports GROUP BY metric ORDER BY c DESC",
        ),
    )
    print("ad_source", q("ads.sqlite", "SELECT ad_source, COUNT(*) FROM ads GROUP BY ad_source"))
    print("eligible", q("case_scopes.sqlite", "SELECT eligible, COUNT(*) FROM case_scopes GROUP BY eligible"))
    print("ab comparisons", q("ab_tests.sqlite", "SELECT COUNT(DISTINCT comparison_id) FROM ab_tests"))
    print(
        "arms != 2",
        q(
            "ab_tests.sqlite",
            "SELECT comparison_id, COUNT(*) FROM ab_tests GROUP BY comparison_id HAVING COUNT(*) <> 2 LIMIT 10",
        ),
    )
    print(
        "settles_on outcomes",
        q(
            "outcome_reports.sqlite",
            "SELECT COUNT(*) FROM outcome_reports WHERE settles_on IS NOT NULL AND settles_on != ''",
        ),
    )
    print(
        "settles_on secondary",
        q(
            "secondary_reports.sqlite",
            "SELECT COUNT(*) FROM secondary_reports WHERE settles_on IS NOT NULL AND settles_on != ''",
        ),
    )
    print(
        "scopes null case_id",
        q("case_scopes.sqlite", "SELECT COUNT(*) FROM case_scopes WHERE case_id IS NULL"),
    )
    print(
        "distinct case_id",
        q(
            "case_scopes.sqlite",
            "SELECT COUNT(DISTINCT case_id) FROM case_scopes WHERE case_id IS NOT NULL",
        ),
    )
    print(
        "peer brands",
        q("ads.sqlite", "SELECT brand, COUNT(*) FROM ads WHERE ad_source = 'peer' GROUP BY brand"),
    )
    print(
        "ad_limits max_spend null",
        q("ad_limits.sqlite", "SELECT COUNT(*) FROM ad_limits WHERE max_spend_usd IS NULL"),
    )


if __name__ == "__main__":
    main()
