"""Класс-анализатор плейлиста с поддержкой истории операций."""

from typing import Any, Callable, Dict, List

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]

class Playlist:
    """Хранит список треков и применяет к ним фильтры с записью истории."""

    def __init__(self, tracks: List[Track]) -> None:
        self._tracks: List[Track] = list(tracks)
        self._history: List[str] = []

    def __call__(self, filter_func: TrackFilter) -> "Playlist":
        """Применяет фильтр к трекам, обновляет состояние и историю."""
        self._tracks = filter_func(self._tracks)
        self._history.append(filter_func.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает текущее количество треков в плейлисте."""
        return len(self._tracks)

    def __str__(self) -> str:
        """Возвращает строковое представление первых трёх треков."""
        if not self._tracks:
            return "Playlist (0 треков): пуст"
        preview_tracks = [
            f"{t.get('title', 'Без названия')} ({t.get('genre', '-')}, {t.get('duration', 0)}с)"
            for t in self._tracks[:3]
        ]
        preview_str = ", ".join(preview_tracks)
        suffix = "..." if len(self._tracks) > 3 else ""
        return f"Playlist ({len(self._tracks)} треков): {preview_str}{suffix}"

    def history(self) -> List[str]:
        """Возвращает копию списка имён применённых фильтров."""
        return list(self._history)

    @property
    def tracks(self) -> List[Track]:
        """Возвращает копию текущего списка треков."""
        return list(self._tracks)