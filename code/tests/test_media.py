"""Media path normalization tests."""

from __future__ import annotations

import unittest

import _support  # noqa: F401

from _support import PATHS
from marketing.evidence import EvidenceStore
from marketing.media import (
    is_text_only_ad,
    media_paths_for_ad,
    split_media_paths,
)


class MediaPathTests(unittest.TestCase):
    def test_empty_and_none(self) -> None:
        self.assertEqual(split_media_paths(""), [])
        self.assertEqual(split_media_paths(None), [])
        self.assertTrue(is_text_only_ad(""))

    def test_single_path(self) -> None:
        paths = media_paths_for_ad("media/starbucks/scheduled-pickup-1094349916323568.mp4")
        self.assertEqual(len(paths), 1)

    def test_carousel_newline_split_from_dataset(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            # Find a known carousel ad (DailyObjects / CHAGEE style)
            rows = store.db.query(
                "ads.sqlite",
                "SELECT ad_id, media_path FROM ads WHERE instr(media_path, char(10)) > 0 LIMIT 1",
            )
            self.assertTrue(rows)
            paths = media_paths_for_ad(rows[0]["media_path"])
            self.assertGreaterEqual(len(paths), 2)
            self.assertTrue(all("\n" not in p for p in paths))
            self.assertTrue(all(p.startswith("media/") for p in paths))


if __name__ == "__main__":
    unittest.main()
