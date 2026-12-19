"""Тесты для класса-конвейера MusicPipeline."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.factories import create_duration_filter, create_genre_filter
from playlistcli.pipeline import MusicPipeline

@pytest.fixture
def pipeline_tracks():
    return [
        {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 354, "bpm": 72},
        {"title": "Play Date", "genre": "Pop", "duration": 179, "bpm": 123},
        {"title": "Animal I Have Become", "genre": "Rock", "duration": 231, "bpm": 122},
        {"title": "Never Too Late", "genre": "Rock", "duration": 209, "bpm": 115},
        {"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110},
        {"title": "Poker Face", "genre": "Pop", "duration": 237, "bpm": 119},
    ]

def test_pipeline_process_applies_filters_sequentially(pipeline_tracks):
    pipe = MusicPipeline([create_genre_filter("Rock"), create_duration_filter(235)])
    result = pipe.process(pipeline_tracks)
    assert [t["title"] for t in result] == ["Animal I Have Become", "Never Too Late", "Numb"]

def test_pipeline_len_returns_filter_count():
    pipe = MusicPipeline([create_genre_filter("Rock"), create_duration_filter(235)])
    assert len(pipe) == 2

def test_pipeline_iter_yields_all_filters():
    filters = [create_genre_filter("Rock"), create_duration_filter(235)]
    pipe = MusicPipeline(filters)
    assert list(pipe) == filters