"""Phase 1 CSV analysis - csv module only. Writes findings to stdout as markdown sections."""
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"

FILES = {
    "marketing_requests": DATASET / "marketing_requests.csv",
    "sample_marketing_requests": DATASET / "sample_marketing_requests.csv",
    "sample_output": DATASET / "sample_output.csv",
    "output_template": DATASET / "output.csv",
}


def infer_type(values):
    """Infer dominant type from non-empty string values."""
    non_empty = [v for v in values if v is not None and str(v).strip() != ""]
    if not non_empty:
        return "empty"
    ints, floats, bools, dates, jsons, urls = 0, 0, 0, 0, 0, 0
    for v in non_empty:
        s = str(v).strip()
        if s.lower() in ("true", "false"):
            bools += 1
            continue
        if s.startswith("{") or s.startswith("["):
            try:
                json.loads(s)
                jsons += 1
                continue
            except json.JSONDecodeError:
                pass
        if re.match(r"^-?\d+$", s):
            ints += 1
            continue
        if re.match(r"^-?\d+\.\d+$", s):
            floats += 1
            continue
        for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                datetime.strptime(s[:19], fmt.replace("T%H:%M:%S", "").replace(" %H:%M:%S", "") if len(s) <= 10 else fmt)
                dates += 1
                break
            except ValueError:
                pass
        else:
            if s.startswith("http") or "/" in s and "." in s:
                urls += 1
    n = len(non_empty)
    counts = {
        "integer": ints,
        "float": floats,
        "boolean": bools,
        "date/datetime": dates,
        "json": jsons,
        "string": n - ints - floats - bools - dates - jsons,
    }
    dominant = max(counts, key=counts.get)
    if counts[dominant] < n * 0.5 and dominant == "string":
        return "mixed"
    return dominant if counts[dominant] >= n * 0.3 else "mixed"


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        cols = reader.fieldnames or []
    return cols, rows


def missing_counts(rows, cols):
    mc = {c: 0 for c in cols}
    for r in rows:
        for c in cols:
            v = r.get(c, "")
            if v is None or str(v).strip() == "":
                mc[c] += 1
    return mc


def sample_rows(rows, n=3):
    if not rows:
        return []
    indices = [0, len(rows) // 2, len(rows) - 1] if len(rows) >= 3 else list(range(len(rows)))
    seen = []
    for i in indices:
        if i not in seen:
            seen.append(i)
    return [(i, rows[i]) for i in seen[:n]]


THEME_PATTERNS = [
    ("allocation", re.compile(r"\ballocation\b|\ballocate\b|\bfund\b|\bbudget split\b", re.I)),
    ("A/B analysis", re.compile(r"\bA/B\b|\bab test\b|\bcomparison\b|\bvariant\b|\bhold fixed\b", re.I)),
    ("creative edit", re.compile(r"\bcreative\b|\bcopy\b|\bheadline\b|\bvideo\b|\btimestamp\b|\bcut\b", re.I)),
    ("pending evidence", re.compile(r"\bpending\b|\bnot yet\b|\bwaiting\b|\bevidence\b|\bas_of\b|\bavailable by\b", re.I)),
    ("peer ads", re.compile(r"\bpeer\b|\bcompetitor\b|\bbenchmark\b|\bsimilar compan", re.I)),
    ("net_value", re.compile(r"\bnet.?value\b|\bnet value\b|\boutcome.?value\b|\bincentive", re.I)),
    ("zero budget", re.compile(r"\bzero budget\b|\b\$0\b|\b0 usd\b|\bno budget\b", re.I)),
    ("test feasibility", re.compile(r"\btest\b|\bpropose\b|\bestimated cost\b|\bfeasib", re.I)),
]


def theme_counts(rows, question_col="question"):
    tc = Counter()
    multi = 0
    for r in rows:
        q = r.get(question_col, "") or ""
        matched = [name for name, pat in THEME_PATTERNS if pat.search(q)]
        for m in matched:
            tc[m] += 1
        if len(matched) >= 3:
            multi += 1
    return tc, multi


def budget_ranges(budgets):
    nums = []
    for b in budgets:
        if b and str(b).strip():
            try:
                nums.append(float(b))
            except ValueError:
                pass
    if not nums:
        return {}
    nums.sort()
    buckets = Counter()
    for x in nums:
        if x == 0:
            buckets["0"] += 1
        elif x < 1000:
            buckets["(0, 1000)"] += 1
        elif x < 10000:
            buckets["[1000, 10000)"] += 1
        elif x < 50000:
            buckets["[10000, 50000)"] += 1
        elif x < 100000:
            buckets["[50000, 100000)"] += 1
        else:
            buckets["[100000+)"] += 1
    return {
        "min": min(nums),
        "max": max(nums),
        "mean": sum(nums) / len(nums),
        "buckets": dict(buckets),
        "n_populated": len(nums),
    }


def analyze_requests(name, path):
    cols, rows = load_csv(path)
    mc = missing_counts(rows, cols)
    id_col = "case_id"
    ids = [r.get(id_col, "") for r in rows]
    unique_ids = len(set(ids))
    dup_ids = [k for k, v in Counter(ids).items() if v > 1]

    col_types = {}
    for c in cols:
        col_types[c] = infer_type([r.get(c) for r in rows])

    lines = []
    lines.append(f"### {name} (`{path.name}`)\n")
    lines.append(f"- **Records:** {len(rows)}")
    lines.append(f"- **Columns ({len(cols)}):** {', '.join(cols)}")
    lines.append(f"- **Unique `{id_col}`:** {unique_ids}" + (f" (duplicates: {dup_ids})" if dup_ids else ""))
    lines.append("\n**Missing values per column:**\n")
    lines.append("| Column | Missing | % |")
    lines.append("| --- | ---: | ---: |")
    for c in cols:
        pct = 100 * mc[c] / len(rows) if rows else 0
        lines.append(f"| `{c}` | {mc[c]} | {pct:.1f}% |")

    lines.append("\n**Inferred types:**\n")
    for c in cols:
        lines.append(f"- `{c}`: {col_types[c]}")

    lines.append("\n**Representative rows** (first, middle, last index):\n")
    for idx, r in sample_rows(rows):
        snippet = {k: (v[:80] + "…" if v and len(v) > 80 else v) for k, v in r.items()}
        lines.append(f"- Row index {idx}: `{json.dumps(snippet, ensure_ascii=False)[:500]}…`" if len(json.dumps(snippet)) > 500 else f"- Row index {idx}: `{json.dumps(snippet, ensure_ascii=False)}`")

    if "campaign_id" in cols:
        lines.append("\n**`campaign_id` distribution:** " + str(dict(Counter(r["campaign_id"] for r in rows).most_common(15))))
    if "objective" in cols:
        lines.append("\n**`objective` distribution:** " + str(dict(Counter(r["objective"] for r in rows))))
    if "success_event" in cols:
        lines.append("\n**`success_event` distribution:** " + str(dict(Counter(r["success_event"] for r in rows))))

    for col in ("secondary_metric", "secondary_operator", "secondary_limit_pct"):
        if col in cols:
            c = Counter(r.get(col, "") or "(empty)" for r in rows)
            lines.append(f"\n**`{col}` distribution:** {dict(c)}")

    if "budget_usd" in cols:
        br = budget_ranges([r.get("budget_usd") for r in rows])
        lines.append(f"\n**`budget_usd`:** {json.dumps(br)}")

    for col in ("outcome_value_usd", "incentive_cost_usd"):
        if col in cols:
            pop = sum(1 for r in rows if r.get(col) and str(r.get(col)).strip())
            lines.append(f"\n**`{col}` populated:** {pop}/{len(rows)} ({100*pop/len(rows):.1f}%)")

    for col in ("as_of", "decision_deadline"):
        if col in cols:
            vals = [r.get(col, "") for r in rows if r.get(col)]
            lines.append(f"\n**`{col}`:** unique={len(set(vals))}; sample={sorted(set(vals))[:5]}")

    qcol = "question" if "question" in cols else next((c for c in cols if "question" in c.lower()), None)
    if qcol:
        tc, multi = theme_counts(rows, qcol)
        lines.append(f"\n**Request themes** (regex on `{qcol}`; rows can match multiple):\n")
        for t, cnt in tc.most_common():
            lines.append(f"- {t}: {cnt} rows ({100*cnt/len(rows):.1f}%)")
        lines.append(f"- Rows matching ≥3 themes: {multi}")

    return lines, set(ids), rows, cols


def deep_merge_keys(obj, prefix="", keys=None):
    if keys is None:
        keys = Counter()
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else k
            keys[p] += 1
            deep_merge_keys(v, p, keys)
    elif isinstance(obj, list) and obj:
        if isinstance(obj[0], dict):
            for item in obj[:5]:
                deep_merge_keys(item, prefix + "[]", keys)
        else:
            keys[prefix + "[]"] += 1
    return keys


def analyze_sample_output(path, sample_requests_rows):
    cols, rows = load_csv(path)
    mc = missing_counts(rows, cols)
    lines = []
    lines.append(f"### sample_output.csv\n")
    lines.append(f"- **Records:** {len(rows)}")
    lines.append(f"- **Columns:** {', '.join(cols)}")

    json_cols = [c for c in cols if c.endswith("_json")]
    field_presence = {jc: Counter() for jc in json_cols}
    null_vs_zero = defaultdict(Counter)
    comp_patterns = {"analyzed": 0, "proposed": 0, "other": 0}
    extra_fields = defaultdict(set)
    budget_checks = []

    known_from_docs = {
        "allocations_json": {"ad_id", "scope_id", "allocation_usd"},
        "decision_metrics_json": set(),  # fill from doc later
        "creative_recommendations_json": set(),
        "comparisons_json": set(),
        "evidence_refs_json": set(),
    }

    for r in rows:
        for jc in json_cols:
            raw = r.get(jc, "").strip()
            if not raw:
                null_vs_zero[jc]["empty_string"] += 1
                continue
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                null_vs_zero[jc]["invalid_json"] += 1
                continue
            if parsed is None:
                null_vs_zero[jc]["json_null"] += 1
            elif parsed == []:
                null_vs_zero[jc]["empty_array"] += 1
            elif parsed == {}:
                null_vs_zero[jc]["empty_object"] += 1
            elif isinstance(parsed, list):
                null_vs_zero[jc]["nonempty_array"] += 1
                for item in parsed:
                    if isinstance(item, dict):
                        for k in item:
                            field_presence[jc][k] += 1
                            if jc == "comparisons_json":
                                status = item.get("status") or item.get("comparison_status") or item.get("type")
                                if status:
                                    comp_patterns[str(status).lower()] = comp_patterns.get(str(status).lower(), 0) + 1
                                if item.get("analyzed") is True or item.get("comparison_type") == "analyzed":
                                    comp_patterns["analyzed"] += 1
                                elif item.get("proposed") is True or item.get("comparison_type") == "proposed":
                                    comp_patterns["proposed"] += 1
            elif isinstance(parsed, dict):
                null_vs_zero[jc]["object"] += 1
                for k in parsed:
                    field_presence[jc][k] += 1

        # budget reconciliation
        alloc_raw = r.get("allocations_json", "")
        unalloc = r.get("unallocated_budget_usd", "")
        case_id = r.get("case_id", "")
        req = next((x for x in sample_requests_rows if x.get("case_id") == case_id), None)
        budget = float(req["budget_usd"]) if req and req.get("budget_usd") else None
        if budget is not None and alloc_raw:
            try:
                allocs = json.loads(alloc_raw)
                s = sum(float(a.get("allocation_usd", a.get("spend_usd", 0)) or 0) for a in allocs) if isinstance(allocs, list) else 0
                u = float(unalloc) if unalloc else 0
                budget_checks.append({
                    "case_id": case_id,
                    "budget": budget,
                    "sum_alloc": s,
                    "unallocated": u,
                    "sum_plus_unalloc": s + u,
                    "match": abs(s + u - budget) < 0.02,
                })
            except (json.JSONDecodeError, TypeError, ValueError):
                pass

    lines.append("\n**JSON column null/empty usage:**\n")
    for jc in json_cols:
        lines.append(f"- `{jc}`: {dict(null_vs_zero[jc])}")

    lines.append("\n**Field frequency in parsed JSON lists/objects** (top fields per column):\n")
    for jc in json_cols:
        top = field_presence[jc].most_common(25)
        lines.append(f"- `{jc}`: {top}")

    lines.append("\n**Comparison patterns (heuristic flags):**\n")
    lines.append(f"- {dict(comp_patterns)}")

    lines.append("\n**Budget reconciliation** (sample requests budget vs sum(allocations)+unallocated):\n")
    matches = sum(1 for b in budget_checks if b["match"])
    lines.append(f"- Checked {len(budget_checks)} rows; exact match (±$0.02): {matches}")
    mismatches = [b for b in budget_checks if not b["match"]]
    if mismatches:
        lines.append(f"- Mismatches: {mismatches[:10]}")

    # Collect all keys for extra field detection
    all_keys = {jc: set() for jc in json_cols}
    for r in rows:
        for jc in json_cols:
            try:
                p = json.loads(r.get(jc) or "null")
                if isinstance(p, list):
                    for it in p:
                        if isinstance(it, dict):
                            all_keys[jc].update(it.keys())
                elif isinstance(p, dict):
                    all_keys[jc].update(p.keys())
            except json.JSONDecodeError:
                pass
    lines.append("\n**All keys observed per JSON column:**\n")
    for jc in json_cols:
        lines.append(f"- `{jc}`: {sorted(all_keys[jc])}")

    lines.append("\n**Representative output row** (first case):\n")
    if rows:
        r0 = rows[0]
        for c in cols:
            v = r0.get(c, "")
            if c.endswith("_json") and v:
                try:
                    v = json.dumps(json.loads(v), indent=2)[:1500]
                except json.JSONDecodeError:
                    pass
            lines.append(f"- `{c}`: truncated preview in full report")

    return lines, {r["case_id"] for r in rows}


def main():
    out_lines = ["# Phase 1 CSV Findings\n", f"Generated by `code/analyze_phase1_csv.py`.\n"]

    mr_lines, mr_ids, _, _ = analyze_requests("marketing_requests.csv (scored)", FILES["marketing_requests"])
    out_lines.extend(mr_lines)

    sm_lines, sm_ids, sm_rows, _ = analyze_requests("sample_marketing_requests.csv", FILES["sample_marketing_requests"])
    out_lines.extend(["\n---\n"])
    out_lines.extend(sm_lines)

    overlap = mr_ids & sm_ids
    out_lines.append("\n---\n### case_id overlap (sample vs scored)\n")
    out_lines.append(f"- Scored unique case_ids: {len(mr_ids)}")
    out_lines.append(f"- Sample unique case_ids: {len(sm_ids)}")
    out_lines.append(f"- **Overlap count:** {len(overlap)}")
    if overlap:
        out_lines.append(f"- Overlapping IDs (sample): {sorted(overlap)[:20]}…" if len(overlap) > 20 else f"- Overlapping IDs: {sorted(overlap)}")
    else:
        out_lines.append("- **No overlap** — sample cases are disjoint from scored set.")

    cols_t, rows_t = load_csv(FILES["output_template"])
    out_lines.append("\n---\n### output.csv (blank template)\n")
    out_lines.append(f"- **Records:** {len(rows_t)} (expected 0 data rows)")
    out_lines.append(f"- **Columns ({len(cols_t)}):** {', '.join(cols_t)}")

    so_lines, _ = analyze_sample_output(FILES["sample_output"], sm_rows)
    out_lines.extend(["\n---\n"])
    out_lines.extend(so_lines)

  # Also basic sample_output file stats
    cols_so, rows_so = load_csv(FILES["sample_output"])
    mc_so = missing_counts(rows_so, cols_so)
    out_lines.append("\n**sample_output.csv missing values:**\n")
    for c in cols_so:
        out_lines.append(f"- `{c}`: {mc_so[c]}")

    md_path = ROOT / "code" / "docs" / "_phase1_csv_findings.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(out_lines)
    md_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {md_path} ({len(text)} chars)")


if __name__ == "__main__":
    main()