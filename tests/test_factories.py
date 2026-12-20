"""Тесты для фабрик фильтров и конвейера."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
    create_title_filter,
)

@pytest.fixture
def sample_tracks():
    """Фикстура с набором из 6 тестовых треков из ЛР 8.
    Зачем: передаёт в каждый тест свежую копию списка, чтобы тесты
    не влияли друг на друга при изменении данных.
    """
    return [
        {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 354, "bpm": 72},
        {"title": "Play Date", "genre": "Pop", "duration": 179, "bpm": 123},
        {"title": "Animal I Have Become", "genre": "Rock", "duration": 231, "bpm": 122},
        {"title": "Never Too Late", "genre": "Rock", "duration": 209, "bpm": 115},
        {"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110},
        {"title": "Poker Face", "genre": "Pop", "duration": 237, "bpm": 119},
    ]

@pytest.mark.parametrize("genre, expected", [("Rock", 4), ("Pop", 2), ("Jazz", 0)])
def test_genre_filter_leaves_matching_tracks(sample_tracks, genre, expected):
    """Проверяет фильтрацию по жанру на 3 наборах данных (Rock, Pop, Jazz).
    Зачем: убедиться, что фабрика запоминает переданный жанр в замыкании
    и возвращает 0 треков, если такого жанра в библиотеке нет.
    """
    fn = create_genre_filter(genre)
    assert len(fn(sample_tracks)) == expected

@pytest.mark.parametrize("limit, expected", [(179, 1), (231, 4), (400, 6), (100, 0)])
def test_duration_filter_leaves_short_tracks(sample_tracks, limit, expected):
    """Проверяет фильтрацию по максимальной длительности (<= limit) на 4 наборах.
    Зачем: проверить точное включение границы (179 сек -> 1 трек)
    и пустой результат при слишком маленьком лимите (100 сек -> 0 треков).
    """
    fn = create_duration_filter(limit)
    assert len(fn(sample_tracks)) == expected

@pytest.mark.parametrize(
    "low, high, expected", [(72, 115, 3), (119, 123, 3), (150, 200, 0)]
)
def test_bpm_filter_leaves_tracks_in_range(sample_tracks, low, high, expected):
    """Проверяет фильтрацию по диапазону темпа [low, high] на 3 наборах.
    Зачем: убедиться, что обе границы диапазона BPM учитываются включительно.
    """
    fn = create_bpm_filter(low, high)
    assert len(fn(sample_tracks)) == expected

def test_factories_handle_empty_input():
    """Проверяет работу всех фабрик на пустом списке треков [].
    Зачем: убедиться, что при пустом входе функции не падают и возвращают [].
    """
    assert create_genre_filter("Rock")([]) == []
    assert create_duration_filter(200)([]) == []
    assert create_bpm_filter(80, 140)([]) == []

def test_factories_with_different_params_are_independent(sample_tracks):
    """Проверяет независимость замыканий при создании двух фильтров одной фабрикой.
    Зачем: убедиться, что rock_fn и pop_fn хранят свои собственные параметры
    и не перезаписывают данные друг друга.
    """
    rock_fn = create_genre_filter("Rock")
    pop_fn = create_genre_filter("Pop")
    assert len(rock_fn(sample_tracks)) == 4
    assert len(pop_fn(sample_tracks)) == 2

def test_create_pipeline_applies_filters_in_order(sample_tracks):
    """Проверяет функциональный конвейер create_pipeline из двух фильтров.
    Зачем: убедиться, что фильтры применяются последовательно
    (сначала Rock -> 4 трека, затем длительность <= 235 сек -> 3 трека).
    """
    pipe = create_pipeline([create_genre_filter("Rock"), create_duration_filter(235)])
    result = pipe(sample_tracks)
    assert [t["title"] for t in result] == [
        "Animal I Have Become",
        "Never Too Late",
        "Numb",
    ]

@pytest.mark.parametrize(
    "substring, expected_titles",
    [
        ("rhapsody", ["Bohemian Rhapsody"]),
        ("late", ["Never Too Late"]),
        ("unknown", []),
    ],
)
def test_title_filter_finds_tracks_case_insensitive(
    sample_tracks, substring, expected_titles
):
    """Проверяет поиск по подстроке в названии без учёта регистра (написан по TDD).
    Зачем: подтвердить корректный поиск подстроки в нижнем/верхнем регистре
    и возврат пустого списка, если совпадений нет.
    """
    fn = create_title_filter(substring)
    assert [t["title"] for t in fn(sample_tracks)] == expected_titles