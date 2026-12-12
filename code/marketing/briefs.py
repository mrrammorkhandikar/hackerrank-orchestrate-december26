"""Campaign brief markdown loader."""

from __future__ import annotations

import re
from pathlib import Path

from .models import CAMPAIGN_BRIEF_FILES, CampaignBrief
from .paths import DatasetPaths

_SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
_CAMPAIGN_ID_RE = re.compile(
    r"\*\*Campaign ID\*\*\s*`?(campaign_\d+)`?",
    re.IGNORECASE,
)


def _parse_sections(markdown: str) -> tuple[str | None, dict[str, str]]:
    title: str | None = None
    lines = markdown.splitlines()
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()

    sections: dict[str, str] = {}
    matches = list(_SECTION_RE.finditer(markdown))
    for idx, match in enumerate(matches):
        name = match.group(1).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(markdown)
        sections[name] = markdown[start:end].strip()
    return title, sections


def _extract_campaign_id(markdown: str, fallback: str | None = None) -> str:
    match = _CAMPAIGN_ID_RE.search(markdown)
    if match:
        return match.group(1)
    if fallback:
        return fallback
    raise ValueError("Could not find Campaign ID in brief markdown")


def load_campaign_brief(path: Path | str) -> CampaignBrief:
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(file_path)
    markdown = file_path.read_text(encoding="utf-8")
    title, sections = _parse_sections(markdown)
    campaign_id = _extract_campaign_id(markdown)
    return CampaignBrief(
        campaign_id=campaign_id,
        filename=file_path.name,
        path=str(file_path.resolve()),
        markdown=markdown,
        title=title,
        sections=sections,
    )


def load_campaign_brief_by_id(
    campaign_id: str,
    paths: DatasetPaths | None = None,
) -> CampaignBrief:
    dataset = paths or DatasetPaths.from_repo_root()
    filename = CAMPAIGN_BRIEF_FILES.get(campaign_id)
    if filename is None:
        # Fallback: scan briefs for matching Campaign ID.
        for candidate in sorted(dataset.campaign_briefs_dir.glob("*.md")):
            brief = load_campaign_brief(candidate)
            if brief.campaign_id == campaign_id:
                return brief
        raise KeyError(f"Unknown campaign_id: {campaign_id}")
    return load_campaign_brief(dataset.campaign_briefs_dir / filename)


def list_campaign_briefs(paths: DatasetPaths | None = None) -> list[CampaignBrief]:
    dataset = paths or DatasetPaths.from_repo_root()
    briefs = [
        load_campaign_brief(path)
        for path in sorted(dataset.campaign_briefs_dir.glob("*.md"))
    ]
    return briefs
