"""Тесты для фабрик фильтров."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)

class TestFactories(unittest.TestCase):
    """Проверка работы замыканий-фильтров."""

    def setUp(self) -> None:
        self.tracks = [
            {"title": "Song A", "genre": "Rock", "duration": 200, "bpm": 120},
            {"title": "Song B", "genre": "Pop", "duration": 150, "bpm": 100},
            {"title": "Song C", "genre": "Rock", "duration": 300, "bpm": 140},
        ]

    def test_genre_filter(self) -> None:
        rock_filter = create_genre_filter("Rock")
        res = rock_filter(self.tracks)
        self.assertEqual([t["title"] for t in res], ["Song A", "Song C"])

    def test_duration_filter(self) -> None:
        short_filter = create_duration_filter(200)
        res = short_filter(self.tracks)
        self.assertEqual([t["title"] for t in res], ["Song A", "Song B"])

    def test_bpm_and_pipeline(self) -> None:
        pipe = create_pipeline([create_genre_filter("Rock"), create_bpm_filter(110, 130)])
        res = pipe(self.tracks)
        self.assertEqual([t["title"] for t in res], ["Song A"])