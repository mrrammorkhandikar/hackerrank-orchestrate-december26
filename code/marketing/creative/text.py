"""Text creative inspection grounded in catalog copy fields."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TextCreativeInspection:
    ad_id: str | None
    ad_copy: str | None
    headline_or_offer: str | None
    cta: str | None
    language_guess: str | None
    audience_language: str | None
    placement_context: str | None
    exact_excerpts: list[str] = field(default_factory=list)
    source: str = "ads.sqlite"

    def as_dict(self) -> dict[str, Any]:
        return {
            "ad_id": self.ad_id,
            "ad_copy": self.ad_copy,
            "headline_or_offer": self.headline_or_offer,
            "cta": self.cta,
            "language_guess": self.language_guess,
            "audience_language": self.audience_language,
            "placement_context": self.placement_context,
            "exact_excerpts": list(self.exact_excerpts),
            "source": self.source,
        }


_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")
_LATIN = re.compile(r"[A-Za-z]")
_SPANISH_MARKERS = re.compile(
    r"[áéíóúñü¿¡]|(\b(prueba|flujo|enlace|completa|cliente|modo de prueba|comparte)\b)",
    re.I,
)
_ENGLISH_MARKERS = re.compile(
    r"\b(the|and|with|your|before|after|complete|payment|checkout|try|share|open)\b",
    re.I,
)


def _guess_language(text: str | None) -> str | None:
    """Heuristic language signal from copy.

    Latin script alone is never labeled as English — Spanish and English both use
    Latin characters. Prefer explicit markers; otherwise report undetermined latin.
    """
    if not text or not str(text).strip():
        return None
    raw = str(text)
    if _CJK.search(raw):
        return "non_latin_script"
    if not _LATIN.search(raw):
        return "unknown"
    has_es = bool(_SPANISH_MARKERS.search(raw))
    has_en = bool(_ENGLISH_MARKERS.search(raw))
    if has_es and not has_en:
        return "spanish_latin_script"
    if has_es and has_en:
        return "mixed_latin_script"
    if has_en and not has_es:
        return "english_latin_script"
    return "latin_script_undetermined"


def _headline_from_copy(copy: str | None) -> str | None:
    if not copy:
        return None
    # First sentence / line as a practical headline/offer excerpt.
    line = str(copy).strip().split("\n")[0].strip()
    parts = re.split(r"(?<=[.!?])\s+", line)
    return (parts[0] if parts else line)[:240] or None


def inspect_text_creative(
    ad: dict[str, Any] | None,
    *,
    scope: dict[str, Any] | None = None,
) -> TextCreativeInspection:
    ad = ad or {}
    scope = scope or {}
    copy = ad.get("ad_copy")
    cta = ad.get("cta")
    excerpts: list[str] = []
    if copy:
        excerpts.append(str(copy))
    if cta:
        excerpts.append(str(cta))
    audience_lang = scope.get("language") or scope.get("audience_language")
    placement = None
    bits = [scope.get("placement"), scope.get("platform"), scope.get("country"), scope.get("region")]
    bits = [str(b) for b in bits if b]
    if bits:
        placement = " / ".join(bits)
    return TextCreativeInspection(
        ad_id=ad.get("ad_id"),
        ad_copy=str(copy) if copy is not None else None,
        headline_or_offer=_headline_from_copy(str(copy) if copy is not None else None),
        cta=str(cta) if cta is not None else None,
        language_guess=_guess_language(str(copy) if copy else None),
        audience_language=str(audience_lang) if audience_lang is not None else None,
        placement_context=placement,
        exact_excerpts=excerpts,
    )
