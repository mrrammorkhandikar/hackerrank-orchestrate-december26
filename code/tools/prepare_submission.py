#!/usr/bin/env python3
"""Submission validation and packaging helpers (does not finalize by default).

Usage:
  python code/tools/prepare_submission.py checklist
  python code/tools/prepare_submission.py stage --stage-dir submission-stage
  python code/tools/prepare_submission.py validate-stage --stage-dir submission-stage
  python code/tools/prepare_submission.py build-code-zip --stage-dir submission-stage --output code.zip --force

Do not run build-code-zip for the final archive until the full scored run and reports exist.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))


EXCLUDE_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".git",
    ".venv",
    "venv",
    "caches",
    "node_modules",
    ".env",
}

EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".zip"}


CHECKLIST = """
Phase 5 / final submission checklist
====================================

code.zip (eventual)
- [ ] Runnable agent (code/main.py and marketing package)
- [ ] Independent evaluator (evaluation/)
- [ ] Supporting tools and prompts
- [ ] requirements.txt / dependency manifests
- [ ] Configuration templates (.env.example)
- [ ] Solution README (code/README.md)
- [ ] Scored runtime traces
- [ ] evaluation/evaluation.md (one verdict per scored case)
- [ ] evaluation/usage_report.md (exact full-run usage)
- [ ] ZIP contains solution files directly (no enclosing code/ directory)
- [ ] Excludes dataset/, venvs, caches, checkpoints, credentials, git metadata

output.csv (eventual; NOT generated in Phase 5)
- [ ] Produced only via solution API / code/main.py
- [ ] 500 rows, exact header, UTF-8 LF
- [ ] Not hand-edited

chat_transcript.zip (eventual)
- [ ] Root contains exactly: log.txt, agent-trace.zip
- [ ] agent-trace.zip holds real Cursor/ChatGPT session exports (not fabricated)
- [ ] log.txt is the append-only development transcript

Coding-session export checklist
- [ ] Finish sessions; close chats so exports flush
- [ ] Stage Cursor agent transcripts under agent-trace/cursor/
- [ ] Stage ChatGPT exports under agent-trace/chatgpt/ if used
- [ ] Redact credentials; note redactions in log.txt
- [ ] python -m zipfile -c agent-trace.zip agent-trace/
- [ ] python -m zipfile -c chat_transcript.zip log.txt agent-trace.zip
- [ ] Verify listing shows only the two root entries
""".strip()


def iter_stage_files(code_dir: Path):
    for path in code_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(code_dir)
        parts = set(rel.parts)
        if parts & EXCLUDE_NAMES:
            continue
        if any(part.startswith(".") and part not in {".env.example"} for part in rel.parts[:-1]):
            # skip hidden dirs except allowing .env.example file at root of code
            if any(p.startswith(".") for p in rel.parts[:-1]):
                continue
        if path.suffix in EXCLUDE_SUFFIXES:
            continue
        if path.name == ".env":
            continue
        # Exclude development probe/cache artifacts under docs
        if path.name.startswith("_phase") and path.suffix == ".py":
            continue
        if "caches" in rel.parts:
            continue
        if "checkpoints" in rel.parts:
            continue
        yield path, rel


def cmd_checklist() -> int:
    print(CHECKLIST)
    return 0


def _stage_scored_traces(stage_dir: Path) -> dict:
    """Copy selected scored runtime traces even though they live under gitignored caches/.

    Destination inside the stage (and eventual code.zip): ``traces/scored/``.
    Does not copy checkpoints, AI caches, or other cache trees.
    """
    src_dir = CODE_DIR / "caches" / "traces" / "scored"
    dest_dir = stage_dir / "traces" / "scored"
    copied = 0
    if not src_dir.is_dir():
        return {"copied": 0, "source": str(src_dir), "missing_source": True}
    dest_dir.mkdir(parents=True, exist_ok=True)
    for path in sorted(src_dir.glob("*.json")):
        (dest_dir / path.name).write_bytes(path.read_bytes())
        copied += 1
    return {
        "copied": copied,
        "source": str(src_dir),
        "destination": "traces/scored/",
        "missing_source": False,
    }


def cmd_stage(stage_dir: Path) -> int:
    if stage_dir.exists():
        print(f"Stage dir exists: {stage_dir} (files will be copied/overwritten individually)")
    stage_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for src, rel in iter_stage_files(CODE_DIR):
        dest = stage_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())
        count += 1
    # Ensure .env.example from repo root if present
    env_example = REPO_ROOT / ".env.example"
    if env_example.is_file():
        (stage_dir / ".env.example").write_bytes(env_example.read_bytes())
        count += 1
    traces_info = _stage_scored_traces(stage_dir)
    count += int(traces_info.get("copied") or 0)
    manifest = {
        "files": count,
        "scored_traces": traces_info,
        "note": (
            "Staged for code.zip; does not include dataset, credentials, checkpoints, "
            "or unrelated caches. Selected scored runtime traces are copied from "
            "code/caches/traces/scored into traces/scored/."
        ),
    }
    (stage_dir / "_stage_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


def cmd_validate_stage(stage_dir: Path) -> int:
    required = [
        "main.py",
        "README.md",
        "requirements.txt",
        "evaluation/main.py",
    ]
    missing = [r for r in required if not (stage_dir / r).is_file()]
    # evaluation reports may be absent until full scored run
    optional = ["evaluation/evaluation.md", "evaluation/usage_report.md"]
    present_optional = [r for r in optional if (stage_dir / r).is_file()]
    trace_dir = stage_dir / "traces" / "scored"
    trace_count = len(list(trace_dir.glob("*.json"))) if trace_dir.is_dir() else 0
    banned = []
    for path in stage_dir.rglob("*"):
        if path.is_dir():
            continue
        rel = str(path.relative_to(stage_dir)).replace("\\", "/")
        if "dataset/" in rel or rel.endswith(".env") or "/caches/" in rel:
            banned.append(rel)
        if "checkpoints" in rel.replace("\\", "/").split("/"):
            banned.append(rel)
    report = {
        "missing_required": missing,
        "optional_reports_present": present_optional,
        "scored_trace_count": trace_count,
        "banned_found": banned,
        "ok": not missing and not banned,
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 2


def cmd_build_code_zip(stage_dir: Path, output: Path, force: bool) -> int:
    if not force:
        print("Refusing to build code.zip without --force (Phase 5: do not finalize yet).")
        return 3
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in stage_dir.rglob("*"):
            if not path.is_file():
                continue
            if path.name == "_stage_manifest.json":
                continue
            arc = path.relative_to(stage_dir).as_posix()
            zf.write(path, arcname=arc)
    print(f"Wrote {output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("checklist")
    p_stage = sub.add_parser("stage")
    p_stage.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_val = sub.add_parser("validate-stage")
    p_val.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_zip = sub.add_parser("build-code-zip")
    p_zip.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_zip.add_argument("--output", type=Path, default=REPO_ROOT / "code.zip")
    p_zip.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "checklist":
        return cmd_checklist()
    if args.cmd == "stage":
        return cmd_stage(args.stage_dir)
    if args.cmd == "validate-stage":
        return cmd_validate_stage(args.stage_dir)
    if args.cmd == "build-code-zip":
        return cmd_build_code_zip(args.stage_dir, args.output, args.force)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
