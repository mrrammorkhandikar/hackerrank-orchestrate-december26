"""Phase 5 tests: entry point, batch, CSV, checkpoints, usage."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests._support import CODE_DIR, PATHS, REPO_ROOT

from marketing.batch import BatchConfig, CheckpointStore, dataset_content_hash, run_batch
from marketing.csv_serialize import (
    CsvSerializationError,
    records_to_csv_text,
    validate_output_csv,
    write_output_csv_atomic,
)
from marketing.solution import Solution
from marketing.version import CHECKPOINT_SCHEMA_VERSION, SOLUTION_VERSION
import main as agent_main


class TestAgentEntryPoint(unittest.TestCase):
    def test_main_sample_single_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "one.csv"
            with mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                code = agent_main.main(
                    [
                        "--sample",
                        "--case",
                        "case_01",
                        "--output",
                        str(out),
                        "--max-concurrency",
                        "1",
                        "--trace-dir",
                        str(Path(tmp) / "traces"),
                    ]
                )
            self.assertEqual(code, 0)
            rows = validate_output_csv(out, expected_case_ids=["case_01"])
            self.assertEqual(len(rows), 1)

    def test_main_help_syntax_flags(self) -> None:
        parser = agent_main.build_parser()
        args = parser.parse_args(["--sample", "--all", "--deterministic", "--resume"])
        self.assertTrue(args.sample)
        self.assertTrue(args.all)
        self.assertTrue(args.deterministic)
        self.assertTrue(args.resume)


class TestCsvSerialization(unittest.TestCase):
    def test_utf8_lf_and_header(self) -> None:
        records = [
            {
                "case_id": "case_x",
                "allocations_json": [],
                "unallocated_budget_usd": 10,
                "decision_metrics_json": [],
                "creative_recommendations_json": [],
                "comparisons_json": [],
                "evidence_refs_json": [],
                "rationale": "ok",
            }
        ]
        text = records_to_csv_text(records)
        self.assertTrue(text.startswith("case_id,allocations_json,"))
        self.assertNotIn("\r", text)
        self.assertIn("[]", text)

    def test_rejects_nan(self) -> None:
        with self.assertRaises(CsvSerializationError):
            records_to_csv_text(
                [
                    {
                        "case_id": "c",
                        "allocations_json": [{"ad_variant_id": "a", "scope": {"scope_id": "s"}, "allocation_usd": float("nan")}],
                        "unallocated_budget_usd": 0,
                        "decision_metrics_json": [],
                        "creative_recommendations_json": [],
                        "comparisons_json": [],
                        "evidence_refs_json": [],
                        "rationale": "x",
                    }
                ]
            )

    def test_duplicate_case_prevention(self) -> None:
        rec = {
            "case_id": "case_x",
            "allocations_json": [],
            "unallocated_budget_usd": 0,
            "decision_metrics_json": [],
            "creative_recommendations_json": [],
            "comparisons_json": [],
            "evidence_refs_json": [],
            "rationale": "x",
        }
        with self.assertRaises(CsvSerializationError):
            records_to_csv_text([rec, dict(rec)])

    def test_atomic_write_and_validate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.csv"
            write_output_csv_atomic(
                path,
                [
                    {
                        "case_id": "case_a",
                        "allocations_json": [],
                        "unallocated_budget_usd": 1,
                        "decision_metrics_json": [],
                        "creative_recommendations_json": [],
                        "comparisons_json": [],
                        "evidence_refs_json": [],
                        "rationale": "a",
                    },
                    {
                        "case_id": "case_b",
                        "allocations_json": [],
                        "unallocated_budget_usd": 2,
                        "decision_metrics_json": [],
                        "creative_recommendations_json": [],
                        "comparisons_json": [],
                        "evidence_refs_json": [],
                        "rationale": "b",
                    },
                ],
            )
            rows = validate_output_csv(path, expected_case_ids=["case_a", "case_b"])
            self.assertEqual([r["case_id"] for r in rows], ["case_a", "case_b"])
            raw = path.read_bytes()
            self.assertNotIn(b"\r", raw)
            raw.decode("utf-8")


class TestBatchAndCheckpoints(unittest.TestCase):
    def test_batch_ordering_and_single_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "batch.csv"
            result = run_batch(
                ["case_02", "case_01"],
                paths=PATHS,
                batch_config=BatchConfig(prefer_sample=True, max_workers=1, deterministic=True),
                output_path=out,
                trace_dir=Path(tmp) / "traces",
            )
            self.assertFalse(result.incomplete)
            self.assertEqual([r.case_id for r in result.ordered_records], ["case_02", "case_01"])
            rows = validate_output_csv(out, expected_case_ids=["case_02", "case_01"])
            self.assertEqual(len(rows), 2)

    def test_checkpoint_resume_and_stale_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ck = Path(tmp) / "ck"
            cfg = BatchConfig(prefer_sample=True, max_workers=1, deterministic=True)
            first = run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                checkpoint_dir=ck,
                resume=False,
                trace_dir=Path(tmp) / "t1",
            )
            self.assertTrue(first.results["case_01"].success)
            second = run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                checkpoint_dir=ck,
                resume=True,
                trace_dir=Path(tmp) / "t2",
            )
            self.assertTrue(second.results["case_01"].from_checkpoint)
            # Stale fingerprint
            meta = json.loads((ck / "_batch_meta.json").read_text(encoding="utf-8"))
            meta["fingerprint"]["solution_version"] = "tampered"
            (ck / "_batch_meta.json").write_text(json.dumps(meta), encoding="utf-8")
            with self.assertRaises(ValueError):
                run_batch(
                    ["case_01"],
                    paths=PATHS,
                    batch_config=cfg,
                    checkpoint_dir=ck,
                    resume=True,
                )

    def test_refuse_incomplete_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bad.csv"

            def boom(*args, **kwargs):
                raise RuntimeError("forced failure")

            with mock.patch("marketing.batch.run_case_pipeline", side_effect=boom):
                with self.assertRaises(RuntimeError):
                    run_batch(
                        ["case_01"],
                        paths=PATHS,
                        batch_config=BatchConfig(prefer_sample=True, max_workers=1, max_retries=0),
                        output_path=out,
                        require_complete_for_output=True,
                    )
            self.assertFalse(out.exists())

    def test_usage_not_double_counted_on_resume(self) -> None:
        from marketing.ai.usage import UsageTracker

        with tempfile.TemporaryDirectory() as tmp:
            ck = Path(tmp) / "ck"
            tracker = UsageTracker()
            cfg = BatchConfig(prefer_sample=True, max_workers=1, deterministic=True)
            run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                usage_tracker=tracker,
                checkpoint_dir=ck,
                resume=False,
            )
            events_after_first = len(tracker.events)
            run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                usage_tracker=tracker,
                checkpoint_dir=ck,
                resume=True,
            )
            # Resume should not append duplicate production usage for the same case work.
            self.assertEqual(len(tracker.events), events_after_first)


class TestSolutionApi(unittest.TestCase):
    def test_solution_run_case(self) -> None:
        sol = Solution.create(deterministic=True)
        plan = sol.run_case("case_01", prefer_sample=True, use_multimodal=False)
        self.assertEqual(plan.case_id, "case_01")
        self.assertIsInstance(plan.allocations_json, list)


if __name__ == "__main__":
    unittest.main()
