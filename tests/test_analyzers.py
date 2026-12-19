"""Тесты для класса-анализатора Playlist."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.analyzers import Playlist
from playlistcli.factories import create_duration_filter, create_genre_filter

@pytest.fixture
def playlist_tracks():
    return [
        {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 354, "bpm": 72},
        {"title": "Play Date", "genre": "Pop", "duration": 179, "bpm": 123},
        {"title": "Animal I Have Become", "genre": "Rock", "duration": 231, "bpm": 122},
        {"title": "Never Too Late", "genre": "Rock", "duration": 209, "bpm": 115},
        {"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110},
        {"title": "Poker Face", "genre": "Pop", "duration": 237, "bpm": 119},
    ]

def test_playlist_len_returns_track_count(playlist_tracks):
    pl = Playlist(playlist_tracks)
    assert len(pl) == 6

def test_playlist_call_filters_tracks_and_returns_self(playlist_tracks):
    pl = Playlist(playlist_tracks)
    returned = pl(create_genre_filter("Rock"))
    assert returned is pl
    assert len(pl) == 4
    assert len(pl.tracks) == 4

def test_playlist_str_returns_readable_representation(playlist_tracks):
    pl = Playlist(playlist_tracks)
    text = str(pl)
    assert "object at" not in text
    assert "Playlist (6 треков):" in text
    assert "..." in text

def test_playlist_history_records_applied_filters(playlist_tracks):
    pl = Playlist(playlist_tracks)
    pl(create_genre_filter("Rock"))(create_duration_filter(235))
    assert pl.history() == ["filter_by_genre", "filter_by_duration"]