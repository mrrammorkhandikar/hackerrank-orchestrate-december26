"""Temporary read-only CSV inspection for Phase 1 analysis."""
import csv
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "dataset"


def analyze_csv(name: str) -> None:
    path = root / name
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        rows = list(reader)
    print("=" * 80)
    print(f"FILE: {name}")
    print(f"records: {len(rows)}")
    print(f"columns ({len(cols)}): {cols}")
    missing = {
        c: sum(1 for r in rows if r.get(c) is None or str(r.get(c, "")).strip() == "")
        for c in cols
    }
    print(f"missing_counts: {[k for k, v in missing.items() if v] or 'none'}")
    print(f"missing_detail: {{{', '.join(f'{k}:{v}' for k, v in missing.items() if v)}}}")
    for c in cols:
        vals = [r[c] for r in rows]
        uniq = len(set(vals))
        interesting = (
            uniq <= 40
            or "id" in c.lower()
            or c
            in (
                "primary_metric",
                "secondary_metric",
                "request_type",
                "primary_objective",
                "campaign_id",
            )
        )
        if interesting:
            print(f"  {c}: unique={uniq}")
            if uniq <= 30:
                ctr = Counter(vals)
                print(f"    values: {dict(ctr.most_common(30))}")
    if rows:
        print("SAMPLE_ROW_0:")
        for c in cols:
            v = rows[0].get(c, "")
            if len(str(v)) > 220:
                v = str(v)[:220] + "..."
            print(f"  {c}: {v}")


def main() -> None:
    for f in [
        "marketing_requests.csv",
        "sample_marketing_requests.csv",
        "sample_output.csv",
        "output.csv",
    ]:
        analyze_csv(f)


if __name__ == "__main__":
    main()
