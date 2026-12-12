"""Read-only evidence retrieval across the eight SQLite sources."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

from .cutoff import (
    CutoffAssessment,
    assess_ad_limit,
    assess_dated_report,
    assess_delivery,
    assess_simple_reported,
    value_present_for_outcome,
    value_present_for_secondary,
)
from .db import DatabaseBundle, RowDict
from .media import is_text_only_ad, media_paths_for_ad
from .paths import DatasetPaths


def _placeholders(n: int) -> str:
    return ",".join("?" * n)


def _with_media_fields(ad: RowDict) -> RowDict:
    out = dict(ad)
    out["media_paths"] = media_paths_for_ad(ad.get("media_path"))
    out["is_text_only"] = is_text_only_ad(ad.get("media_path"))
    return out


def _annotate(
    row: RowDict,
    assessment: CutoffAssessment,
    *,
    source_id_field: str | None = None,
) -> RowDict:
    out = dict(row)
    out["cutoff_status"] = assessment.status
    out["available_for_decision"] = assessment.available_for_decision
    out["cutoff_reason"] = assessment.reason
    if source_id_field and source_id_field in row:
        out["source_id"] = row[source_id_field]
    return out


@dataclass
class EvidenceStore:
    """Deterministic retrieval helpers preserving original source IDs."""

    db: DatabaseBundle
    paths: DatasetPaths = field(init=False)

    def __post_init__(self) -> None:
        self.paths = self.db.paths

    @classmethod
    def open(cls, paths: DatasetPaths | None = None) -> EvidenceStore:
        dataset = paths or DatasetPaths.from_repo_root()
        return cls(db=DatabaseBundle.open(dataset))

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> EvidenceStore:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # --- Ads -----------------------------------------------------------------

    def get_ad(self, ad_id: str) -> RowDict | None:
        row = self.db.query_one(
            "ads.sqlite",
            "SELECT * FROM ads WHERE ad_id = ?",
            (ad_id,),
        )
        return _with_media_fields(row) if row else None

    def get_ads_by_campaign(
        self,
        campaign_id: str,
        *,
        ad_source: str | None = None,
    ) -> list[RowDict]:
        if ad_source is None:
            rows = self.db.query(
                "ads.sqlite",
                "SELECT * FROM ads WHERE campaign_id = ? ORDER BY ad_id",
                (campaign_id,),
            )
        else:
            rows = self.db.query(
                "ads.sqlite",
                "SELECT * FROM ads WHERE campaign_id = ? AND ad_source = ? ORDER BY ad_id",
                (campaign_id, ad_source),
            )
        return [_with_media_fields(r) for r in rows]

    def get_peer_ads(self, campaign_id: str) -> list[RowDict]:
        return self.get_ads_by_campaign(campaign_id, ad_source="peer")

    def get_ads_by_ids(self, ad_ids: Sequence[str]) -> list[RowDict]:
        ids = list(dict.fromkeys(ad_ids))
        if not ids:
            return []
        rows = self.db.query(
            "ads.sqlite",
            f"SELECT * FROM ads WHERE ad_id IN ({_placeholders(len(ids))}) ORDER BY ad_id",
            ids,
        )
        return [_with_media_fields(r) for r in rows]

    # --- Case scopes ---------------------------------------------------------

    def get_scopes_for_case(
        self,
        case_id: str,
        *,
        eligible_only: bool | None = None,
    ) -> list[RowDict]:
        sql = "SELECT * FROM case_scopes WHERE case_id = ?"
        params: list[Any] = [case_id]
        if eligible_only is True:
            sql += " AND eligible = 1"
        elif eligible_only is False:
            sql += " AND eligible = 0"
        sql += " ORDER BY scope_id"
        return self.db.query("case_scopes.sqlite", sql, params)

    def get_scope(self, scope_id: str) -> RowDict | None:
        return self.db.query_one(
            "case_scopes.sqlite",
            "SELECT * FROM case_scopes WHERE scope_id = ?",
            (scope_id,),
        )

    # --- Deliveries ----------------------------------------------------------

    def get_delivery(self, delivery_id: str) -> RowDict | None:
        return self.db.query_one(
            "delivery_report.sqlite",
            "SELECT * FROM delivery_report WHERE delivery_id = ?",
            (delivery_id,),
        )

    def get_deliveries_by_scope(
        self,
        scope_id: str,
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        rows = self.db.query(
            "delivery_report.sqlite",
            "SELECT * FROM delivery_report WHERE scope_id = ? ORDER BY delivery_date, delivery_id",
            (scope_id,),
        )
        return self._filter_deliveries(rows, as_of=as_of, include_future=include_future)

    def get_deliveries_by_ad(
        self,
        ad_id: str,
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        rows = self.db.query(
            "delivery_report.sqlite",
            "SELECT * FROM delivery_report WHERE ad_id = ? ORDER BY delivery_date, delivery_id",
            (ad_id,),
        )
        return self._filter_deliveries(rows, as_of=as_of, include_future=include_future)

    def get_deliveries_for_scopes(
        self,
        scope_ids: Sequence[str],
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        ids = list(dict.fromkeys(scope_ids))
        if not ids:
            return []
        rows = self.db.query(
            "delivery_report.sqlite",
            f"SELECT * FROM delivery_report WHERE scope_id IN ({_placeholders(len(ids))}) "
            "ORDER BY delivery_date, delivery_id",
            ids,
        )
        return self._filter_deliveries(rows, as_of=as_of, include_future=include_future)

    def _filter_deliveries(
        self,
        rows: list[RowDict],
        *,
        as_of: str | None,
        include_future: bool,
    ) -> list[RowDict]:
        if as_of is None:
            return [dict(r, source_id=r["delivery_id"]) for r in rows]
        out: list[RowDict] = []
        for row in rows:
            assessment = assess_delivery(row.get("delivery_date"), as_of)
            annotated = _annotate(row, assessment, source_id_field="delivery_id")
            if assessment.status == "future" and not include_future:
                continue
            out.append(annotated)
        return out

    # --- Outcome reports -----------------------------------------------------

    def get_outcome_reports_by_delivery(
        self,
        delivery_id: str,
        *,
        as_of: str | None = None,
        event: str | None = None,
        include_pending: bool = True,
        include_future: bool = False,
    ) -> list[RowDict]:
        sql = "SELECT * FROM outcome_reports WHERE delivery_id = ?"
        params: list[Any] = [delivery_id]
        if event is not None:
            sql += " AND event = ?"
            params.append(event)
        sql += " ORDER BY reported_on, report_id"
        rows = self.db.query("outcome_reports.sqlite", sql, params)
        return self._filter_dated_reports(
            rows,
            as_of=as_of,
            include_pending=include_pending,
            include_future=include_future,
            value_present_fn=value_present_for_outcome,
            source_id_field="report_id",
        )

    def get_outcome_reports_for_deliveries(
        self,
        delivery_ids: Sequence[str],
        *,
        as_of: str | None = None,
        event: str | None = None,
        include_pending: bool = True,
        include_future: bool = False,
    ) -> list[RowDict]:
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = f"SELECT * FROM outcome_reports WHERE delivery_id IN ({_placeholders(len(ids))})"
        params: list[Any] = list(ids)
        if event is not None:
            sql += " AND event = ?"
            params.append(event)
        sql += " ORDER BY delivery_id, reported_on, report_id"
        rows = self.db.query("outcome_reports.sqlite", sql, params)
        return self._filter_dated_reports(
            rows,
            as_of=as_of,
            include_pending=include_pending,
            include_future=include_future,
            value_present_fn=value_present_for_outcome,
            source_id_field="report_id",
        )

    # --- Secondary reports ---------------------------------------------------

    def get_secondary_reports_by_delivery(
        self,
        delivery_id: str,
        *,
        as_of: str | None = None,
        metric: str | None = None,
        include_pending: bool = True,
        include_future: bool = False,
    ) -> list[RowDict]:
        sql = "SELECT * FROM secondary_reports WHERE delivery_id = ?"
        params: list[Any] = [delivery_id]
        if metric is not None:
            sql += " AND metric = ?"
            params.append(metric)
        sql += " ORDER BY reported_on, report_id"
        rows = self.db.query("secondary_reports.sqlite", sql, params)
        return self._filter_dated_reports(
            rows,
            as_of=as_of,
            include_pending=include_pending,
            include_future=include_future,
            value_present_fn=value_present_for_secondary,
            source_id_field="report_id",
        )

    def get_secondary_reports_for_deliveries(
        self,
        delivery_ids: Sequence[str],
        *,
        as_of: str | None = None,
        metric: str | None = None,
        include_pending: bool = True,
        include_future: bool = False,
    ) -> list[RowDict]:
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = (
            f"SELECT * FROM secondary_reports WHERE delivery_id IN ({_placeholders(len(ids))})"
        )
        params: list[Any] = list(ids)
        if metric is not None:
            sql += " AND metric = ?"
            params.append(metric)
        sql += " ORDER BY delivery_id, reported_on, report_id"
        rows = self.db.query("secondary_reports.sqlite", sql, params)
        return self._filter_dated_reports(
            rows,
            as_of=as_of,
            include_pending=include_pending,
            include_future=include_future,
            value_present_fn=value_present_for_secondary,
            source_id_field="report_id",
        )

    def _filter_dated_reports(
        self,
        rows: list[RowDict],
        *,
        as_of: str | None,
        include_pending: bool,
        include_future: bool,
        value_present_fn,
        source_id_field: str,
    ) -> list[RowDict]:
        if as_of is None:
            return [_annotate(r, CutoffAssessment("confirmed", True, "no cutoff"), source_id_field=source_id_field) for r in rows]
        out: list[RowDict] = []
        for row in rows:
            assessment = assess_dated_report(
                reported_on=row.get("reported_on"),
                settles_on=row.get("settles_on"),
                as_of=as_of,
                value_present=value_present_fn(row),
            )
            annotated = _annotate(row, assessment, source_id_field=source_id_field)
            if assessment.status == "future" and not include_future:
                continue
            if assessment.status == "pending" and not include_pending:
                continue
            out.append(annotated)
        return out

    # --- Ad limits -----------------------------------------------------------

    def get_ad_limits(
        self,
        *,
        scope_id: str | None = None,
        ad_id: str | None = None,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        clauses: list[str] = []
        params: list[Any] = []
        if scope_id is not None:
            clauses.append("scope_id = ?")
            params.append(scope_id)
        if ad_id is not None:
            clauses.append("ad_id = ?")
            params.append(ad_id)
        sql = "SELECT * FROM ad_limits"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY effective_on, limit_id"
        rows = self.db.query("ad_limits.sqlite", sql, params)
        if as_of is None:
            return [dict(r, source_id=r["limit_id"]) for r in rows]
        out: list[RowDict] = []
        for row in rows:
            assessment = assess_ad_limit(
                effective_on=row.get("effective_on"),
                reported_on=row.get("reported_on"),
                as_of=as_of,
            )
            annotated = _annotate(row, assessment, source_id_field="limit_id")
            if assessment.status == "future" and not include_future:
                continue
            out.append(annotated)
        return out

    # --- A/B tests -----------------------------------------------------------

    def get_ab_test_rows(
        self,
        *,
        comparison_id: str | None = None,
        delivery_id: str | None = None,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        clauses: list[str] = []
        params: list[Any] = []
        if comparison_id is not None:
            clauses.append("comparison_id = ?")
            params.append(comparison_id)
        if delivery_id is not None:
            clauses.append("delivery_id = ?")
            params.append(delivery_id)
        sql = "SELECT * FROM ab_tests"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY comparison_id, arm_id, delivery_id"
        rows = self.db.query("ab_tests.sqlite", sql, params)
        return self._filter_simple_reported(
            rows,
            as_of=as_of,
            include_future=include_future,
            source_id_field="comparison_id",
        )

    def get_completed_ab_comparisons_for_deliveries(
        self,
        delivery_ids: Sequence[str],
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[dict[str, Any]]:
        """Group arm rows into comparison objects; preserve multi-delivery arms."""
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        rows = self.db.query(
            "ab_tests.sqlite",
            f"SELECT * FROM ab_tests WHERE delivery_id IN ({_placeholders(len(ids))}) "
            "ORDER BY comparison_id, arm_id, delivery_id",
            ids,
        )
        filtered = self._filter_simple_reported(
            rows,
            as_of=as_of,
            include_future=include_future,
            source_id_field="comparison_id",
        )
        # Expand to full comparison membership for any comparison touched by these deliveries,
        # still respecting as_of on each arm row.
        comparison_ids = sorted({r["comparison_id"] for r in filtered})
        comparisons: list[dict[str, Any]] = []
        for comparison_id in comparison_ids:
            all_rows = self.get_ab_test_rows(
                comparison_id=comparison_id,
                as_of=as_of,
                include_future=include_future,
            )
            if not all_rows:
                continue
            arms: dict[str, list[RowDict]] = {}
            for row in all_rows:
                arms.setdefault(row["arm_id"], []).append(row)
            first = all_rows[0]
            comparisons.append(
                {
                    "comparison_id": comparison_id,
                    "source_id": comparison_id,
                    "reported_on": first.get("reported_on"),
                    "changed_element": first.get("changed_element"),
                    "held_fixed": first.get("held_fixed"),
                    "assignment_method": first.get("assignment_method"),
                    "arms": [
                        {
                            "arm_id": arm_id,
                            "delivery_ids": [r["delivery_id"] for r in arm_rows],
                            "rows": arm_rows,
                        }
                        for arm_id, arm_rows in sorted(arms.items())
                    ],
                    "cutoff_status": first.get("cutoff_status"),
                    "available_for_decision": first.get("available_for_decision"),
                }
            )
        return comparisons

    # --- Video segments ------------------------------------------------------

    def get_video_segments_by_delivery(
        self,
        delivery_id: str,
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        rows = self.db.query(
            "video_segment_metrics.sqlite",
            "SELECT * FROM video_segment_metrics WHERE delivery_id = ? "
            "ORDER BY segment_start_ms, segment_report_id",
            (delivery_id,),
        )
        return self._filter_simple_reported(
            rows,
            as_of=as_of,
            include_future=include_future,
            source_id_field="segment_report_id",
        )

    def get_video_segments_for_deliveries(
        self,
        delivery_ids: Sequence[str],
        *,
        as_of: str | None = None,
        include_future: bool = False,
    ) -> list[RowDict]:
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        rows = self.db.query(
            "video_segment_metrics.sqlite",
            f"SELECT * FROM video_segment_metrics WHERE delivery_id IN ({_placeholders(len(ids))}) "
            "ORDER BY delivery_id, segment_start_ms, segment_report_id",
            ids,
        )
        return self._filter_simple_reported(
            rows,
            as_of=as_of,
            include_future=include_future,
            source_id_field="segment_report_id",
        )

    def _filter_simple_reported(
        self,
        rows: list[RowDict],
        *,
        as_of: str | None,
        include_future: bool,
        source_id_field: str,
    ) -> list[RowDict]:
        if as_of is None:
            return [dict(r, source_id=r[source_id_field]) for r in rows]
        out: list[RowDict] = []
        for row in rows:
            assessment = assess_simple_reported(row.get("reported_on"), as_of)
            annotated = _annotate(row, assessment, source_id_field=source_id_field)
            if assessment.status == "future" and not include_future:
                continue
            out.append(annotated)
        return out

    # --- Aggregation helpers -------------------------------------------------

    def list_accessible_sources(self) -> list[str]:
        """Return the eight SQLite filenames after opening each successfully."""
        names = list(self.paths.all_sqlite_paths().keys())
        for name in names:
            self.db.connection(name)
        return names
