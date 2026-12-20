"""Тесты для класса-анализатора Playlist."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.analyzers import Playlist
from playlistcli.factories import create_duration_filter, create_genre_filter

@pytest.fixture
def playlist_tracks():
    """Фикстура с 6 треками для проверки методов класса Playlist."""
    return [
        {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 354, "bpm": 72},
        {"title": "Play Date", "genre": "Pop", "duration": 179, "bpm": 123},
        {"title": "Animal I Have Become", "genre": "Rock", "duration": 231, "bpm": 122},
        {"title": "Never Too Late", "genre": "Rock", "duration": 209, "bpm": 115},
        {"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110},
        {"title": "Poker Face", "genre": "Pop", "duration": 237, "bpm": 119},
    ]

def test_playlist_len_returns_track_count(playlist_tracks):
    """Проверяет магический метод __len__ у объекта Playlist.
    Зачем: убедиться, что стандартная функция len(pl) возвращает число треков (6).
    """
    pl = Playlist(playlist_tracks)
    assert len(pl) == 6

def test_playlist_call_filters_tracks_and_returns_self(playlist_tracks):
    """Проверяет вызов экземпляра pl(filter_fn) как функции (__call__).
    Зачем: убедиться, что вызов обновляет список треков внутри плейлиста
    и возвращает сам объект self для построения цепочек вызовов.
    """
    pl = Playlist(playlist_tracks)
    returned = pl(create_genre_filter("Rock"))
    assert returned is pl
    assert len(pl) == 4
    assert len(pl.tracks) == 4

def test_playlist_str_returns_readable_representation(playlist_tracks):
    """Проверяет человекочитаемое строковое представление __str__.
    Зачем: убедиться, что str(pl) выводит количество треков и первые названия,
    а не технический адрес объекта в памяти ('object at 0x...').
    """
    pl = Playlist(playlist_tracks)
    text = str(pl)
    assert "object at" not in text
    assert "Playlist (6 треков):" in text
    assert "..." in text

def test_playlist_history_records_applied_filters(playlist_tracks):
    """Проверяет метод history() при цепочке из нескольких фильтров.
    Зачем: убедиться, что Playlist запоминает имена всех применённых
    функций-фильтров в точном порядке их вызова.
    """
    pl = Playlist(playlist_tracks)
    pl(create_genre_filter("Rock"))(create_duration_filter(235))
    assert pl.history() == ["filter_by_genre", "filter_by_duration"]