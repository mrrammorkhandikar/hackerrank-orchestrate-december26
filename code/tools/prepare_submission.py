#!/usr/bin/env python3
"""Submission validation and packaging helpers (does not finalize by default).

Usage:
  python code/tools/prepare_submission.py checklist
  python code/tools/prepare_submission.py stage --stage-dir submission-stage --fresh
  python code/tools/prepare_submission.py validate-stage --stage-dir submission-stage
  python code/tools/prepare_submission.py build-code-zip --stage-dir submission-stage --output code.zip --force

Do not run build-code-zip for the final archive until the full scored run and reports exist.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))


# Explicit allowlist of solution trees/files required in code.zip.
ALLOW_TOP_LEVEL_FILES = {
    "main.py",
    "README.md",
    "requirements.txt",
    ".env.example",
}
ALLOW_TOP_LEVEL_DIRS = {
    "marketing",
    "evaluation",
    "tools",
    "traces",
}

EXCLUDE_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".git",
    ".venv",
    "venv",
    "env",
    "caches",
    "checkpoints",
    "dev_outputs",
    "dataset",
    "node_modules",
    ".idea",
    ".vscode",
    "submission-stage",
    "agent-trace",
    "tests",  # tests stay in repo; not required in scored zip
}

EXCLUDE_FILE_NAMES = {
    ".env",
    ".DS_Store",
    "Thumbs.db",
    "_stage_manifest.json",
}

EXCLUDE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".zip",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
}

BANNED_NAME_PATTERNS = (
    re.compile(r"(^|/)\.env$", re.I),
    re.compile(r"(^|/)id_rsa", re.I),
    re.compile(r"\.pem$", re.I),
    re.compile(r"credentials", re.I),
    re.compile(r"secret", re.I),
)

CHECKLIST = """
Phase 6C / final submission checklist
=====================================

code.zip (eventual)
- [ ] Runnable agent (main.py and marketing package)
- [ ] Independent evaluator (evaluation/)
- [ ] Supporting tools and prompts
- [ ] requirements.txt / dependency manifests
- [ ] Configuration templates (.env.example)
- [ ] Solution README (README.md)
- [ ] Exactly 500 scored runtime traces under traces/scored/
- [ ] evaluation/evaluation.md (one verdict per scored case)
- [ ] evaluation/usage_report.md (exact full-run usage)
- [ ] ZIP contains solution files directly (no enclosing code/ directory)
- [ ] Excludes dataset/, venvs, caches, checkpoints, credentials, git metadata, dev_outputs/

output.csv (eventual; keep validated baseline until authorized AI run replaces it)
- [ ] Produced only via solution API / main.py
- [ ] 500 rows, exact header, UTF-8 LF
- [ ] Not hand-edited

chat_transcript.zip (eventual)
- [ ] Root contains exactly: log.txt, agent-trace.zip
- [ ] agent-trace.zip holds real Cursor/ChatGPT session exports (not fabricated)
- [ ] log.txt is the append-only development transcript
""".strip()


def _is_excluded(rel: Path) -> bool:
    parts = rel.parts
    if any(p in EXCLUDE_DIR_NAMES for p in parts[:-1]):
        return True
    if rel.name in EXCLUDE_FILE_NAMES:
        return True
    if rel.suffix.lower() in EXCLUDE_SUFFIXES:
        return True
    if rel.name.startswith("_phase") and rel.suffix == ".py":
        return True
    if rel.name.startswith("_tmp"):
        return True
    posix = rel.as_posix()
    if any(pat.search(posix) for pat in BANNED_NAME_PATTERNS):
        # Allow .env.example only
        if rel.name != ".env.example":
            return True
    return False


def iter_allowlisted_files(code_dir: Path):
    """Yield (src, rel) for allowlisted solution files only."""
    for name in sorted(ALLOW_TOP_LEVEL_FILES):
        path = code_dir / name
        if path.is_file() and not _is_excluded(Path(name)):
            yield path, Path(name)

    # Repo-root .env.example is preferred when staging later.
    for dirname in sorted(ALLOW_TOP_LEVEL_DIRS - {"traces"}):
        root = code_dir / dirname
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(code_dir)
            if _is_excluded(rel):
                continue
            yield path, rel


def cmd_checklist() -> int:
    print(CHECKLIST)
    return 0


def _load_scored_case_ids() -> set[str]:
    csv_path = REPO_ROOT / "dataset" / "marketing_requests.csv"
    if not csv_path.is_file():
        return set()
    with csv_path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return {str(row["case_id"]) for row in reader if row.get("case_id")}


def _stage_scored_traces(stage_dir: Path) -> dict:
    """Copy selected scored runtime traces into traces/scored/."""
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


def _scrub_absolute_paths(stage_dir: Path) -> int:
    """Remove unnecessary machine-specific absolute paths from staged JSON metadata."""
    scrubbed = 0
    root_s = str(REPO_ROOT).replace("\\", "/")
    code_s = str(CODE_DIR).replace("\\", "/")
    for path in stage_dir.rglob("*.json"):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if root_s not in text.replace("\\", "/") and code_s not in text.replace("\\", "/"):
            continue
        new = text.replace(str(REPO_ROOT), "<REPO_ROOT>").replace(str(CODE_DIR), "<CODE_DIR>")
        new = new.replace(str(REPO_ROOT).replace("\\", "/"), "<REPO_ROOT>")
        new = new.replace(str(CODE_DIR).replace("\\", "/"), "<CODE_DIR>")
        if new != text:
            path.write_text(new, encoding="utf-8")
            scrubbed += 1
    return scrubbed


def cmd_stage(stage_dir: Path, *, fresh: bool = True) -> int:
    if stage_dir.exists():
        if not fresh:
            print(
                f"ERROR: Stage dir exists: {stage_dir}. "
                "Pass --fresh to delete and recreate (required to prevent stale files)."
            )
            return 2
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for src, rel in iter_allowlisted_files(CODE_DIR):
        dest = stage_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())
        count += 1

    env_example = REPO_ROOT / ".env.example"
    if env_example.is_file():
        (stage_dir / ".env.example").write_bytes(env_example.read_bytes())
        count += 1
    elif not (stage_dir / ".env.example").is_file():
        # Prefer placeholder template if missing.
        (stage_dir / ".env.example").write_text(
            "MARKETING_AI_PROVIDER=fallback\nMARKETING_AI_ALLOW_PAID=0\nGOOGLE_API_KEY=\nOPENAI_API_KEY=\n",
            encoding="utf-8",
        )
        count += 1

    traces_info = _stage_scored_traces(stage_dir)
    count += int(traces_info.get("copied") or 0)
    scrubbed = _scrub_absolute_paths(stage_dir)

    manifest = {
        "files": count,
        "scored_traces": traces_info,
        "absolute_paths_scrubbed_files": scrubbed,
        "fresh_stage": True,
        "note": (
            "Allowlisted stage for code.zip. Excludes dataset, credentials, checkpoints, "
            "dev_outputs, venvs, caches (except selected scored traces copied into traces/scored/)."
        ),
    }
    (stage_dir / "_stage_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


def _validate_run_coherence(stage_dir: Path) -> list[str]:
    """Ensure evaluation report, usage report, and traces look like one run."""
    errors: list[str] = []
    eval_md = stage_dir / "evaluation" / "evaluation.md"
    usage_md = stage_dir / "evaluation" / "usage_report.md"
    if not eval_md.is_file():
        errors.append("missing evaluation/evaluation.md")
    if not usage_md.is_file():
        errors.append("missing evaluation/usage_report.md")

    scored_ids = _load_scored_case_ids()
    trace_dir = stage_dir / "traces" / "scored"
    if not trace_dir.is_dir():
        errors.append("missing traces/scored/")
        return errors

    traces = list(trace_dir.glob("*.json"))
    if len(traces) != 500:
        errors.append(f"expected 500 scored traces, found {len(traces)}")

    ids: list[str] = []
    for path in traces:
        case_id = path.stem
        ids.append(case_id)
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            errors.append(f"invalid trace JSON: {path.name}")
            continue
        embedded = str(payload.get("case_id") or case_id)
        if embedded != case_id:
            errors.append(f"trace filename/case_id mismatch: {path.name}")

    if len(ids) != len(set(ids)):
        errors.append("duplicate scored traces detected")

    if scored_ids:
        unexpected = sorted(set(ids) - scored_ids)
        missing = sorted(scored_ids - set(ids))
        if unexpected:
            errors.append(f"unexpected scored case IDs in traces: {unexpected[:5]}")
        if missing:
            errors.append(f"missing scored case IDs in traces: {missing[:5]}")

        if eval_md.is_file():
            text = eval_md.read_text(encoding="utf-8")
            mentioned = set(re.findall(r"\bcase_\d+\b", text))
            # Soft check: evaluation should mention most scored cases.
            if scored_ids and len(mentioned & scored_ids) < min(400, len(scored_ids)):
                errors.append(
                    "evaluation.md does not appear to cover the scored case set for this run"
                )

    # Nested zips / dataset / credentials
    for path in stage_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(stage_dir).as_posix()
        if rel.endswith(".zip"):
            errors.append(f"nested zip not allowed: {rel}")
        if rel.startswith("dataset/") or "/dataset/" in rel:
            errors.append(f"dataset file not allowed: {rel}")
        if path.name == ".env":
            errors.append(f"credentials file not allowed: {rel}")
        if path.name == ".env.example":
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                raw = line.strip()
                if not raw or raw.startswith("#") or "=" not in raw:
                    continue
                key, value = raw.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key in {"GOOGLE_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY"} and value:
                    errors.append(f"non-empty credential placeholder in .env.example: {key}")
        if "caches/" in rel and not rel.startswith("traces/"):
            errors.append(f"cache artifact not allowed: {rel}")
        if "checkpoints" in rel.split("/"):
            errors.append(f"checkpoint artifact not allowed: {rel}")
        if "dev_outputs/" in rel:
            errors.append(f"dev_outputs artifact not allowed: {rel}")
    return errors


def cmd_validate_stage(stage_dir: Path, *, require_reports: bool = True) -> int:
    missing = []
    for name in ("main.py", "README.md", "requirements.txt"):
        if not (stage_dir / name).is_file():
            missing.append(name)
    if not (stage_dir / "marketing").is_dir():
        missing.append("marketing/")
    if not (stage_dir / "evaluation" / "main.py").is_file():
        missing.append("evaluation/main.py")

    errors = list(missing)
    if require_reports:
        errors.extend(_validate_run_coherence(stage_dir))
    else:
        # Still reject banned content even when reports are optional.
        for path in stage_dir.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(stage_dir).as_posix()
            if path.name == ".env" or rel.endswith(".zip") or rel.startswith("dataset/"):
                errors.append(f"banned content: {rel}")

    report = {
        "missing_required": missing,
        "errors": errors,
        "ok": not errors,
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 2


def cmd_build_code_zip(stage_dir: Path, output: Path, force: bool) -> int:
    if not force:
        print("Refusing to build code.zip without --force (do not finalize yet).")
        return 3
    # Refuse when staging validation fails.
    rc = cmd_validate_stage(stage_dir, require_reports=True)
    if rc != 0:
        print("Archive validation failed; refusing to build code.zip.")
        return 2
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


def cmd_verify_extract_layout(archive: Path, extract_dir: Path) -> int:
    """Extract code.zip into a clean directory and check runnable layout."""
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True)
    with zipfile.ZipFile(archive, "r") as zf:
        zf.extractall(extract_dir)
    required = ["main.py", "README.md", "requirements.txt", "marketing", "evaluation/main.py"]
    missing = [r for r in required if not (extract_dir / r).exists()]
    report = {
        "extract_dir": str(extract_dir),
        "missing": missing,
        "ok": not missing,
        "note": (
            "After extract, run with dataset path discovery from a checkout that still has "
            "dataset/ + AGENTS.md, or pass --repo-root to the original challenge root."
        ),
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("checklist")
    p_stage = sub.add_parser("stage")
    p_stage.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_stage.add_argument(
        "--fresh",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Delete and recreate stage dir (default: true)",
    )
    p_val = sub.add_parser("validate-stage")
    p_val.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_val.add_argument(
        "--require-reports",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    p_zip = sub.add_parser("build-code-zip")
    p_zip.add_argument("--stage-dir", type=Path, default=REPO_ROOT / "submission-stage")
    p_zip.add_argument("--output", type=Path, default=REPO_ROOT / "code.zip")
    p_zip.add_argument("--force", action="store_true")
    p_ext = sub.add_parser("verify-extract-layout")
    p_ext.add_argument("--archive", type=Path, required=True)
    p_ext.add_argument("--extract-dir", type=Path, default=REPO_ROOT / "code/dev_outputs/extract_smoke")
    args = parser.parse_args(argv)
    if args.cmd == "checklist":
        return cmd_checklist()
    if args.cmd == "stage":
        return cmd_stage(args.stage_dir, fresh=bool(args.fresh))
    if args.cmd == "validate-stage":
        return cmd_validate_stage(args.stage_dir, require_reports=bool(args.require_reports))
    if args.cmd == "build-code-zip":
        return cmd_build_code_zip(args.stage_dir, args.output, args.force)
    if args.cmd == "verify-extract-layout":
        return cmd_verify_extract_layout(args.archive, args.extract_dir)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
