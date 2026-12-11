"""Тесты для конвейера MusicPipeline."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from playlistcli.factories import create_duration_filter, create_genre_filter
from playlistcli.pipeline import MusicPipeline

class TestMusicPipeline(unittest.TestCase):
    """Проверка конвейера MusicPipeline."""

    def test_pipeline_len_iter_and_process(self) -> None:
        tracks = [
            {"title": "Song A", "genre": "Rock", "duration": 200, "bpm": 120},
            {"title": "Song B", "genre": "Rock", "duration": 300, "bpm": 120},
        ]
        f1 = create_genre_filter("Rock")
        f2 = create_duration_filter(250)
        pipe = MusicPipeline([f1, f2])

        self.assertEqual(len(pipe), 2)
        self.assertEqual(list(pipe), [f1, f2])
        res = pipe.process(tracks, verbose=False)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "Song A")