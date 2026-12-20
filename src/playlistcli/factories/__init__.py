"""Подпакет фабрик-замыканий для фильтрации треков."""

from .filters import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
    create_title_filter,
)

__all__ = [
    "create_genre_filter",
    "create_duration_filter",
    "create_bpm_filter",
    "create_pipeline",
    "create_title_filter",
]