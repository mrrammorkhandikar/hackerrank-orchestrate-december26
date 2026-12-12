"""Tests for path resolution and request/brief loaders."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from _support import PATHS, REPO_ROOT

from marketing.briefs import list_campaign_briefs, load_campaign_brief_by_id
from marketing.context import build_case_context
from marketing.db import DatabaseBundle
from marketing.paths import DatasetPaths, resolve_repo_root
from marketing.requests_loader import (
    load_sample_requests,
    load_scored_requests,
)


class PathResolutionTests(unittest.TestCase):
    def test_resolve_repo_root_from_nested_cwd_independent_start(self) -> None:
        root = resolve_repo_root(PATHS.dataset_dir / "campaign_briefs")
        self.assertEqual(root, REPO_ROOT)

    def test_all_eight_sqlite_files_exist(self) -> None:
        names = PATHS.all_sqlite_paths()
        self.assertEqual(len(names), 8)
        for name, path in names.items():
            self.assertTrue(path.is_file(), msg=name)


class RequestLoaderTests(unittest.TestCase):
    def test_scored_request_count(self) -> None:
        rows = load_scored_requests(PATHS)
        self.assertEqual(len(rows), 500)
        self.assertTrue(all(r.case_id.startswith("case_") for r in rows))

    def test_sample_request_count_and_case_01(self) -> None:
        rows = load_sample_requests(PATHS)
        self.assertEqual(len(rows), 37)
        by_id = {r.case_id: r for r in rows}
        self.assertIn("case_01", by_id)
        case_01 = by_id["case_01"]
        self.assertEqual(case_01.campaign_id, "campaign_03")
        self.assertEqual(case_01.as_of, "2026-06-05")
        self.assertEqual(str(case_01.budget_usd), "180.0")
        self.assertEqual(case_01.objective, "cost_per_outcome")
        self.assertEqual(case_01.secondary_operator, "<=")

    def test_sample_and_scored_case_ids_disjoint(self) -> None:
        sample_ids = {r.case_id for r in load_sample_requests(PATHS)}
        scored_ids = {r.case_id for r in load_scored_requests(PATHS)}
        self.assertEqual(sample_ids & scored_ids, set())


class BriefLoaderTests(unittest.TestCase):
    def test_all_thirty_briefs_load(self) -> None:
        briefs = list_campaign_briefs(PATHS)
        self.assertEqual(len(briefs), 30)
        ids = {b.campaign_id for b in briefs}
        self.assertEqual(len(ids), 30)

    def test_starbucks_brief_by_campaign_id(self) -> None:
        brief = load_campaign_brief_by_id("campaign_03", PATHS)
        self.assertEqual(brief.filename, "starbucks.md")
        self.assertIn("Campaign ID", brief.markdown)
        self.assertTrue(brief.title)


class DatabaseAccessTests(unittest.TestCase):
    def test_readonly_bundle_opens_all_sources(self) -> None:
        with DatabaseBundle.open(PATHS) as db:
            for filename in PATHS.all_sqlite_paths():
                conn = db.connection(filename)
                table = db.table_name(filename)
                count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                self.assertGreater(count, 0, msg=filename)


class CaseContextTests(unittest.TestCase):
    def test_build_case_01_context(self) -> None:
        ctx = build_case_context("case_01", paths=PATHS)
        self.assertEqual(ctx.case_id, "case_01")
        self.assertEqual(ctx.campaign_id, "campaign_03")
        self.assertEqual(len(ctx.scopes), 2)
        self.assertEqual(set(ctx.scope_ids(eligible_only=True)), {"scope_29", "scope_110"})
        self.assertTrue(any(a["ad_id"] == "ad_12" for a in ctx.campaign_ads))

    def test_paths_independent_of_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # resolve_repo_root should still find repo from absolute start, not cwd
            start = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                resolve_repo_root(start)
            nested = DatasetPaths.from_repo_root(REPO_ROOT)
            self.assertEqual(nested.repo_root, REPO_ROOT)


if __name__ == "__main__":
    unittest.main()
