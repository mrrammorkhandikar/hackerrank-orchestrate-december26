"""Strict CSV serialization for official output.csv records."""

from __future__ import annotations

import csv
import io
import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from .validate import OUTPUT_COLUMNS

OUTPUT_HEADER = ",".join(OUTPUT_COLUMNS)


class CsvSerializationError(ValueError):
    """Raised when an output CSV fails contract validation."""


def _reject_non_finite(obj: Any, path: str = "$") -> None:
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            raise CsvSerializationError(f"Non-finite float at {path}")
    elif isinstance(obj, dict):
        for key, value in obj.items():
            _reject_non_finite(value, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            _reject_non_finite(value, f"{path}[{idx}]")


def dumps_json_cell(value: Any) -> str:
    """Compact single-line JSON for a CSV cell; arrays of objects only."""
    if value is None:
        raise CsvSerializationError("JSON cell cannot be None; use []")
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as exc:
            raise CsvSerializationError(f"Invalid JSON cell: {exc}") from exc
        value = parsed
    if not isinstance(value, list):
        raise CsvSerializationError("JSON cells must be arrays")
    for item in value:
        if not isinstance(item, dict):
            raise CsvSerializationError("JSON cells must be arrays of objects")
    _reject_non_finite(value)
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def normalize_record(record: Mapping[str, Any]) -> dict[str, str]:
    """Normalize a PlanRecord-like mapping into CSV string cells."""
    missing = [c for c in OUTPUT_COLUMNS if c not in record]
    if missing:
        raise CsvSerializationError(f"Record missing columns: {missing}")
    case_id = str(record["case_id"]).strip()
    if not case_id:
        raise CsvSerializationError("case_id is empty")
    unallocated = record["unallocated_budget_usd"]
    if isinstance(unallocated, bool) or unallocated is None:
        raise CsvSerializationError("unallocated_budget_usd must be numeric")
    try:
        unallocated_num = float(unallocated) if not isinstance(unallocated, (int, float)) else float(unallocated)
    except (TypeError, ValueError) as exc:
        raise CsvSerializationError(f"Invalid unallocated_budget_usd: {unallocated!r}") from exc
    if math.isnan(unallocated_num) or math.isinf(unallocated_num):
        raise CsvSerializationError("unallocated_budget_usd is non-finite")
    # Prefer integer string when whole dollars.
    if float(unallocated_num).is_integer():
        unallocated_out = str(int(unallocated_num))
    else:
        unallocated_out = format(unallocated_num, "f").rstrip("0").rstrip(".")
    rationale = record["rationale"]
    if not isinstance(rationale, str):
        raise CsvSerializationError("rationale must be a string")
    return {
        "case_id": case_id,
        "allocations_json": dumps_json_cell(record["allocations_json"]),
        "unallocated_budget_usd": unallocated_out,
        "decision_metrics_json": dumps_json_cell(record["decision_metrics_json"]),
        "creative_recommendations_json": dumps_json_cell(record["creative_recommendations_json"]),
        "comparisons_json": dumps_json_cell(record["comparisons_json"]),
        "evidence_refs_json": dumps_json_cell(record["evidence_refs_json"]),
        "rationale": rationale,
    }


def records_to_csv_text(records: Sequence[Mapping[str, Any]]) -> str:
    """Serialize records to UTF-8 CSV text with LF endings and exact header."""
    seen: set[str] = set()
    rows: list[dict[str, str]] = []
    for record in records:
        row = normalize_record(record)
        cid = row["case_id"]
        if cid in seen:
            raise CsvSerializationError(f"Duplicate case_id: {cid}")
        seen.add(cid)
        rows.append(row)

    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(
        buffer,
        fieldnames=list(OUTPUT_COLUMNS),
        lineterminator="\n",
        quoting=csv.QUOTE_MINIMAL,
        extrasaction="raise",
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    text = buffer.getvalue()
    if "\r" in text:
        raise CsvSerializationError("CSV text unexpectedly contains CR")
    return text


def write_output_csv_atomic(path: Path | str, records: Sequence[Mapping[str, Any]]) -> Path:
    """Write CSV atomically (temp file + replace) using UTF-8 and LF."""
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = records_to_csv_text(records)
    payload = text.encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(prefix=dest.name + ".", suffix=".tmp", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, dest)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise
    return dest


def read_output_csv(path: Path | str) -> list[dict[str, str]]:
    """Read an output CSV and enforce header / encoding / line-ending basics."""
    raw = Path(path).read_bytes()
    if b"\r\n" in raw or raw.count(b"\r") > 0:
        # Allow reading CRLF files for diagnostics but flag as invalid for official output.
        text = raw.decode("utf-8")
        has_cr = True
    else:
        text = raw.decode("utf-8")
        has_cr = False
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise CsvSerializationError("CSV has no header")
    if tuple(reader.fieldnames) != OUTPUT_COLUMNS:
        raise CsvSerializationError(
            f"Header mismatch: got {list(reader.fieldnames)!r} expected {list(OUTPUT_COLUMNS)!r}"
        )
    rows = list(reader)
    if has_cr:
        raise CsvSerializationError("Official output.csv must use LF line endings (found CR)")
    return rows


def validate_output_csv(
    path: Path | str,
    *,
    expected_case_ids: Sequence[str] | None = None,
) -> list[dict[str, str]]:
    """Read back and validate every record against the output contract."""
    rows = read_output_csv(path)
    seen: set[str] = set()
    for row in rows:
        cid = row.get("case_id", "")
        if not cid:
            raise CsvSerializationError("Empty case_id in CSV")
        if cid in seen:
            raise CsvSerializationError(f"Duplicate case_id in CSV: {cid}")
        seen.add(cid)
        # Re-normalize to ensure JSON cells are compact arrays of objects.
        normalize_record(row)
        for col in (
            "allocations_json",
            "decision_metrics_json",
            "creative_recommendations_json",
            "comparisons_json",
            "evidence_refs_json",
        ):
            parsed = json.loads(row[col])
            if not isinstance(parsed, list):
                raise CsvSerializationError(f"{cid}: {col} is not an array")
            for item in parsed:
                if not isinstance(item, dict):
                    raise CsvSerializationError(f"{cid}: {col} contains non-object")
        try:
            float(row["unallocated_budget_usd"])
        except ValueError as exc:
            raise CsvSerializationError(f"{cid}: invalid unallocated_budget_usd") from exc
        if not isinstance(row.get("rationale"), str):
            raise CsvSerializationError(f"{cid}: rationale missing")

    if expected_case_ids is not None:
        expected = list(expected_case_ids)
        if len(rows) != len(expected):
            raise CsvSerializationError(
                f"Row count {len(rows)} != expected {len(expected)}"
            )
        actual_ids = [r["case_id"] for r in rows]
        if actual_ids != expected:
            missing = [c for c in expected if c not in seen]
            extra = [c for c in actual_ids if c not in set(expected)]
            raise CsvSerializationError(
                f"case_id ordering/coverage mismatch; missing={missing[:10]} extra={extra[:10]}"
            )
    return rows


def iter_plan_rows(records: Iterable[Mapping[str, Any]]) -> list[dict[str, str]]:
    return [normalize_record(r) for r in records]
