"""Portable path resolution for the challenge repository."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

_SQLITE_FILES = (
    "ads.sqlite",
    "case_scopes.sqlite",
    "delivery_report.sqlite",
    "outcome_reports.sqlite",
    "secondary_reports.sqlite",
    "ad_limits.sqlite",
    "ab_tests.sqlite",
    "video_segment_metrics.sqlite",
)


def resolve_repo_root(start: Path | None = None) -> Path:
    """Walk upward from *start* (or this file) until AGENTS.md + dataset/ are found."""
    here = (start or Path(__file__)).resolve()
    if here.is_file():
        here = here.parent
    for candidate in (here, *here.parents):
        if (candidate / "AGENTS.md").is_file() and (candidate / "dataset").is_dir():
            return candidate
    raise FileNotFoundError(
        "Could not locate repository root (expected AGENTS.md and dataset/)."
    )


@dataclass(frozen=True)
class DatasetPaths:
    """Absolute paths to kickoff inputs under dataset/."""

    repo_root: Path

    @classmethod
    def from_repo_root(cls, repo_root: Path | None = None) -> DatasetPaths:
        return cls(repo_root=resolve_repo_root(repo_root) if repo_root else resolve_repo_root())

    @property
    def dataset_dir(self) -> Path:
        return self.repo_root / "dataset"

    @property
    def scored_requests_csv(self) -> Path:
        return self.dataset_dir / "marketing_requests.csv"

    @property
    def sample_requests_csv(self) -> Path:
        return self.dataset_dir / "sample_marketing_requests.csv"

    @property
    def sample_output_csv(self) -> Path:
        return self.dataset_dir / "sample_output.csv"

    @property
    def output_template_csv(self) -> Path:
        return self.dataset_dir / "output.csv"

    @property
    def campaign_briefs_dir(self) -> Path:
        return self.dataset_dir / "campaign_briefs"

    @property
    def media_dir(self) -> Path:
        return self.dataset_dir / "media"

    def sqlite_path(self, filename: str) -> Path:
        if filename not in _SQLITE_FILES:
            raise ValueError(f"Unknown SQLite dataset file: {filename}")
        path = self.dataset_dir / filename
        if not path.is_file():
            raise FileNotFoundError(path)
        return path

    def all_sqlite_paths(self) -> dict[str, Path]:
        return {name: self.sqlite_path(name) for name in _SQLITE_FILES}
