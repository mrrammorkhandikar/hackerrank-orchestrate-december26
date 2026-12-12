"""Generate Phase 1 SQLite findings markdown (read-only)."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "dataset"
OUT = ROOT / "code" / "docs" / "_phase1_sqlite_findings.md"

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

ID_SUFFIXES = ("_id",)
ID_NAMES = {
    "id",
    "case_id",
    "scope_id",
    "campaign_id",
    "ad_id",
    "delivery_id",
    "report_id",
    "comparison_id",
    "test_id",
    "segment_id",
    "client_id",
    "market_id",
    "channel_id",
    "audience_id",
    "creative_id",
    "variant_id",
}

DATE_HINTS = (
    "date",
    "time",
    "timestamp",
    "as_of",
    "window",
    "start",
    "end",
    "deadline",
    "created",
    "updated",
    "reported",
)


def trunc(val, max_len: int = 120) -> str:
    if val is None:
        return "NULL"
    s = str(val)
    if len(s) > max_len:
        return s[: max_len - 3] + "..."
    return s


def is_id_column(name: str) -> bool:
    n = name.lower()
    if n in ID_NAMES or n.endswith("_id"):
        return True
    return False


def is_date_column(name: str) -> bool:
    n = name.lower()
    return any(h in n for h in DATE_HINTS)


def connect_ro(db_path: Path) -> sqlite3.Connection:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    return con


def analyze_table(cur: sqlite3.Cursor, table: str) -> dict:
    info = list(cur.execute(f"PRAGMA table_info('{table}')"))
    columns = [
        {
            "cid": c[0],
            "name": c[1],
            "type": c[2] or "ANY",
            "notnull": bool(c[3]),
            "default": c[4],
            "pk": c[5],
        }
        for c in info
    ]
    col_names = [c["name"] for c in columns]
    pks = [c["name"] for c in columns if c["pk"]]

    fks_raw = list(cur.execute(f"PRAGMA foreign_key_list('{table}')"))
    fks = [
        {
            "id": fk[0],
            "seq": fk[1],
            "table": fk[2],
            "from": fk[3],
            "to": fk[4],
            "on_update": fk[5],
            "on_delete": fk[6],
            "match": fk[7],
        }
        for fk in fks_raw
    ]

    row_count = cur.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]

    null_counts = {}
    for c in col_names:
        n = cur.execute(
            f'SELECT COUNT(*) FROM "{table}" WHERE "{c}" IS NULL '
            f'OR (typeof("{c}") = "text" AND TRIM("{c}") = "")'
        ).fetchone()[0]
        if n:
            null_counts[c] = n

    samples = []
    for row in cur.execute(f'SELECT * FROM "{table}" LIMIT 2'):
        samples.append({k: trunc(row[k]) for k in row.keys()})

    distinct_ids = {}
    for c in col_names:
        if is_id_column(c):
            distinct_ids[c] = cur.execute(
                f'SELECT COUNT(DISTINCT "{c}") FROM "{table}"'
            ).fetchone()[0]

    date_stats = {}
    for c in col_names:
        if is_date_column(c):
            try:
                mn, mx = cur.execute(
                    f'SELECT MIN("{c}"), MAX("{c}") FROM "{table}"'
                ).fetchone()
                date_stats[c] = {"min": trunc(mn, 80), "max": trunc(mx, 80)}
            except sqlite3.OperationalError:
                date_stats[c] = {"error": "could not compute min/max"}

    return {
        "columns": columns,
        "primary_keys": pks,
        "foreign_keys": fks,
        "row_count": row_count,
        "null_or_empty": null_counts,
        "samples": samples,
        "distinct_id_counts": distinct_ids,
        "date_stats": date_stats,
    }


def collect_id_values(cur: sqlite3.Cursor, table: str, col: str, limit: int = 5) -> list:
    rows = cur.execute(
        f'SELECT DISTINCT "{col}" FROM "{table}" ORDER BY "{col}" LIMIT {limit}'
    ).fetchall()
    return [r[0] for r in rows]


def analyze_all() -> tuple[dict, dict]:
    """Returns db_analyses, id_catalog for join probing."""
    db_analyses = {}
    id_catalog: dict[str, list[dict]] = {}  # col_name -> [{db, table, count, samples}]

    for db_name in DBS:
        path = DATASET / db_name
        entry = {"path": str(path), "exists": path.exists(), "tables": {}}
        if not path.exists():
            db_analyses[db_name] = entry
            continue
        entry["size_bytes"] = path.stat().st_size
        con = connect_ro(path)
        cur = con.cursor()
        tables = [
            r[0]
            for r in cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        for table in tables:
            ta = analyze_table(cur, table)
            entry["tables"][table] = ta
            for c, cnt in ta["distinct_id_counts"].items():
                samples = collect_id_values(cur, table, c, 3)
                rec = {
                    "db": db_name,
                    "table": table,
                    "distinct": cnt,
                    "row_count": ta["row_count"],
                    "samples": samples,
                }
                id_catalog.setdefault(c, []).append(rec)
        con.close()
        db_analyses[db_name] = entry
    return db_analyses, id_catalog


def probe_joins(db_analyses: dict, id_catalog: dict) -> list[dict]:
    """Sample-based overlap checks between tables sharing column names."""
    probes = []
    # pairs: same column name in different db/table
    for col, locations in sorted(id_catalog.items()):
        if len(locations) < 2:
            continue
        for i, a in enumerate(locations):
            for b in locations[i + 1 :]:
                path_a = DATASET / a["db"]
                path_b = DATASET / b["db"]
                con_a = connect_ro(path_a)
                con_b = connect_ro(path_b)
                try:
                    overlap = con_a.execute(
                        f"""
                        SELECT COUNT(*) FROM (
                          SELECT DISTINCT a."{col}" FROM "{a['table']}" AS a
                          WHERE a."{col}" IS NOT NULL
                            AND a."{col}" IN (
                              SELECT "{col}" FROM "{b['table']}"
                            )
                        )
                        """
                    ).fetchone()[0]
                    only_a = con_a.execute(
                        f"""
                        SELECT COUNT(DISTINCT "{col}") FROM "{a['table']}" a
                        WHERE a."{col}" IS NOT NULL
                          AND a."{col}" NOT IN (SELECT "{col}" FROM "{b['table']}")
                        """
                    ).fetchone()[0]
                    # b's orphans vs a need attach if different db
                    if a["db"] == b["db"]:
                        only_b = con_a.execute(
                            f"""
                            SELECT COUNT(DISTINCT "{col}") FROM "{b['table']}" b
                            WHERE b."{col}" IS NOT NULL
                              AND b."{col}" NOT IN (SELECT "{col}" FROM "{a['table']}")
                            """
                        ).fetchone()[0]
                    else:
                        only_b = con_b.execute(
                            f"""
                            SELECT COUNT(DISTINCT "{col}") FROM "{b['table']}" b
                            WHERE b."{col}" IS NOT NULL
                              AND b."{col}" NOT IN (SELECT "{col}" FROM "{a['table']}")
                            """
                        ).fetchone()[0]
                except sqlite3.OperationalError as e:
                    overlap, only_a, only_b = -1, -1, -1
                    err = str(e)
                else:
                    err = None
                finally:
                    con_a.close()
                    con_b.close()

                if a["db"] != b["db"] and overlap == -1:
                    # cross-db: attach and retry
                    con = connect_ro(path_a)
                    try:
                        con.execute(f"ATTACH DATABASE ? AS db_b", (str(path_b),))
                        overlap = con.execute(
                            f"""
                            SELECT COUNT(*) FROM (
                              SELECT DISTINCT a."{col}" FROM "{a['table']}" AS a
                              WHERE a."{col}" IS NOT NULL
                                AND a."{col}" IN (
                                  SELECT "{col}" FROM db_b."{b['table']}"
                                )
                            )
                            """
                        ).fetchone()[0]
                        only_a = con.execute(
                            f"""
                            SELECT COUNT(DISTINCT "{col}") FROM "{a['table']}"
                            WHERE "{col}" IS NOT NULL
                              AND "{col}" NOT IN (
                                SELECT "{col}" FROM db_b."{b['table']}"
                              )
                            """
                        ).fetchone()[0]
                        only_b = con.execute(
                            f"""
                            SELECT COUNT(DISTINCT "{col}") FROM db_b."{b['table']}"
                            WHERE "{col}" IS NOT NULL
                              AND "{col}" NOT IN (
                                SELECT "{col}" FROM "{a['table']}"
                              )
                            """
                        ).fetchone()[0]
                        err = None
                    except sqlite3.OperationalError as e2:
                        err = str(e2)
                    finally:
                        con.close()

                probes.append(
                    {
                        "column": col,
                        "left": f"{a['db']}.{a['table']}",
                        "right": f"{b['db']}.{b['table']}",
                        "distinct_overlap": overlap,
                        "only_left": only_a,
                        "only_right": only_b,
                        "error": err,
                        "likely_join": overlap > 0 and only_a == 0 and only_b == 0,
                        "partial_join": overlap > 0
                        and (only_a > 0 or only_b > 0),
                    }
                )
    return probes


def fmt_columns(cols: list[dict]) -> str:
    lines = []
    for c in cols:
        pk = " **PK**" if c["pk"] else ""
        nn = " NOT NULL" if c["notnull"] else ""
        dfl = f" DEFAULT {c['default']}" if c["default"] is not None else ""
        lines.append(f"| `{c['name']}` | {c['type']} |{pk}{nn}{dfl} |")
    return "\n".join(lines) if lines else "_none_"


def render_markdown(db_analyses: dict, id_catalog: dict, probes: list[dict]) -> str:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    parts = [
        "# Phase 1 SQLite Dataset Findings",
        "",
        f"Generated: {ts} (read-only inspection via `sqlite3` URI `?mode=ro`).",
        "",
        "## Database index",
        "",
        "| Database | Size (bytes) | Tables |",
        "|----------|--------------|--------|",
    ]
    for db_name in DBS:
        e = db_analyses.get(db_name, {})
        if not e.get("exists"):
            parts.append(f"| `{db_name}` | — | _missing_ |")
            continue
        parts.append(
            f"| `{db_name}` | {e.get('size_bytes', 0)} | {', '.join(f'`{t}`' for t in e['tables'])} |"
        )

    for db_name in DBS:
        e = db_analyses.get(db_name, {})
        parts.extend(["", f"## `{db_name}`", ""])
        if not e.get("exists"):
            parts.append("_File not found._")
            continue
        for table, ta in e["tables"].items():
            parts.extend(
                [
                    f"### Table `{table}`",
                    "",
                    f"**Row count:** {ta['row_count']}",
                    "",
                    "**Columns:**",
                    "",
                    "| Column | Type | Notes |",
                    "|--------|------|-------|",
                    fmt_columns(ta["columns"]),
                    "",
                ]
            )
            if ta["primary_keys"]:
                parts.append(f"**Primary key(s):** {', '.join(f'`{p}`' for p in ta['primary_keys'])}")
            else:
                parts.append("**Primary key(s):** _none declared in PRAGMA table_info_")
            parts.append("")
            if ta["foreign_keys"]:
                parts.append("**Foreign keys (declared):**")
                parts.append("")
                for fk in ta["foreign_keys"]:
                    parts.append(
                        f"- `{fk['from']}` → `{fk['table']}.{fk['to']}` "
                        f"(ON UPDATE {fk['on_update']}, ON DELETE {fk['on_delete']})"
                    )
            else:
                parts.append("**Foreign keys (declared):** none")
            parts.append("")
            if ta["null_or_empty"]:
                parts.append("**Null / empty counts (non-zero only):**")
                for k, v in sorted(ta["null_or_empty"].items()):
                    parts.append(f"- `{k}`: {v}")
            else:
                parts.append("**Null / empty counts:** none")
            parts.append("")
            if ta["distinct_id_counts"]:
                parts.append("**Distinct counts (ID-like columns):**")
                for k, v in sorted(ta["distinct_id_counts"].items()):
                    parts.append(f"- `{k}`: {v}")
                parts.append("")
            if ta["date_stats"]:
                parts.append("**Date / timestamp columns (min / max):**")
                for k, st in sorted(ta["date_stats"].items()):
                    if "error" in st:
                        parts.append(f"- `{k}`: _{st['error']}_")
                    else:
                        parts.append(f"- `{k}`: min=`{st['min']}`, max=`{st['max']}`")
                parts.append("")
            parts.append("**Sample rows (1–2):**")
            parts.append("")
            for i, row in enumerate(ta["samples"]):
                parts.append(f"Row {i + 1}:")
                parts.append("```json")
                parts.append(json.dumps(row, indent=2))
                parts.append("```")
                parts.append("")

    parts.extend(
        [
            "## Cross-database ID column catalog",
            "",
            "Columns sharing names across tables (for join planning; **verify overlap** below).",
            "",
        ]
    )
    for col, locs in sorted(id_catalog.items()):
        parts.append(f"### `{col}`")
        parts.append("")
        for loc in locs:
            samp = ", ".join(repr(s) for s in loc["samples"][:3])
            parts.append(
                f"- `{loc['db']}.{loc['table']}` — distinct={loc['distinct']}, "
                f"rows={loc['row_count']}, samples=[{samp}]"
            )
        parts.append("")

    parts.extend(
        [
            "## Cross-database join probes (value overlap)",
            "",
            "For each pair of tables sharing a column name: count of distinct values in both, "
            "only in left, only in right. `likely_join` means full subset match both ways "
            "(same ID universe in sample tables).",
            "",
            "| Column | Left | Right | Overlap | Only left | Only right | Notes |",
            "|--------|------|-------|---------|-----------|------------|-------|",
        ]
    )
    for p in sorted(probes, key=lambda x: (x["column"], x["left"], x["right"])):
        note = ""
        if p.get("error"):
            note = f"error: {p['error'][:60]}"
        elif p.get("likely_join"):
            note = "full overlap"
        elif p.get("partial_join"):
            note = "partial overlap"
        elif p["distinct_overlap"] == 0:
            note = "**no overlap — IDs not interchangeable**"
        parts.append(
            f"| `{p['column']}` | `{p['left']}` | `{p['right']}` | "
            f"{p['distinct_overlap']} | {p['only_left']} | {p['only_right']} | {note} |"
        )

    parts.extend(
        [
            "",
            "## Logical join keys (inferred)",
            "",
            "Use declared FKs where present; otherwise use overlap table above and samples.",
            "Treat similarly named columns as join keys **only** when overlap is complete or "
            "documented in case scopes / delivery lineage.",
            "",
        ]
    )
    return "\n".join(parts) + "\n"


def main() -> None:
    db_analyses, id_catalog = analyze_all()
    probes = probe_joins(db_analyses, id_catalog)
    md = render_markdown(db_analyses, id_catalog, probes)
    OUT.write_text(md, encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} ({len(md)} chars, {len(probes)} join probes)")


if __name__ == "__main__":
    main()