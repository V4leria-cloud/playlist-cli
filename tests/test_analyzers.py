"""Тесты для класса Playlist."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from playlistcli.analyzers import Playlist
from playlistcli.factories import create_genre_filter

class TestPlaylist(unittest.TestCase):
    """Проверка магических методов и истории класса Playlist."""

    def test_call_len_and_history(self) -> None:
        tracks = [
            {"title": "Song A", "genre": "Rock", "duration": 200, "bpm": 120},
            {"title": "Song B", "genre": "Pop", "duration": 150, "bpm": 100},
        ]
        pl = Playlist(tracks)
        self.assertEqual(len(pl), 2)
        pl(create_genre_filter("Rock"))
        self.assertEqual(len(pl), 1)
        self.assertEqual(pl.history(), ["filter_by_genre"])
        self.assertIn("Song A", str(pl))

    def test_empty_playlist_str(self) -> None:
        pl = Playlist([])
        self.assertEqual(str(pl), "Playlist (0 треков): пуст")