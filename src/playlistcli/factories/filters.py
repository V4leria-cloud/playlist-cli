"""Фабрики фильтров и конвейер замыканий для музыкальных треков."""

from typing import Any, Callable, Dict, List

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]

def create_genre_filter(genre: str) -> TrackFilter:
    """Возвращает фильтр, оставляющий только треки заданного жанра."""
    def filter_by_genre(tracks: List[Track]) -> List[Track]:
        return [track for track in tracks if track.get("genre") == genre]
    return filter_by_genre

def create_duration_filter(max_seconds: int) -> TrackFilter:
    """Возвращает фильтр, оставляющий треки не длиннее max_seconds секунд."""
    def filter_by_duration(tracks: List[Track]) -> List[Track]:
        return [track for track in tracks if track.get("duration", 0) <= max_seconds]
    return filter_by_duration

def create_bpm_filter(min_bpm: int, max_bpm: int) -> TrackFilter:
    """Возвращает фильтр, оставляющий треки с темпом в диапазоне [min_bpm, max_bpm]."""
    def filter_by_bpm(tracks: List[Track]) -> List[Track]:
        return [
            track for track in tracks
            if min_bpm <= track.get("bpm", 0) <= max_bpm
        ]
    return filter_by_bpm

def create_pipeline(filters: List[TrackFilter]) -> TrackFilter:
    """Возвращает функцию, последовательно применяющую список фильтров."""
    def pipeline(tracks: List[Track]) -> List[Track]:
        result = tracks
        for filter_func in filters:
            result = filter_func(result)
        return result
    return pipeline
def create_title_filter(substring: str) -> TrackFilter:
    """Создаёт фильтр по подстроке в названии трека (без учёта регистра)."""
    needle = substring.lower()
    def filter_by_title(tracks: List[Track]) -> List[Track]:
        return [track for track in tracks if needle in track.get("title", "").lower()]
    return filter_by_title