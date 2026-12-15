"""Конвейер последовательной обработки музыкальных треков."""

import logging
from typing import Any, Callable, Dict, Iterator, List

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]

logger = logging.getLogger("playlistcli.pipeline")

class MusicPipeline:
    """Последовательно применяет список фильтров к списку треков."""

    def __init__(self, filters: List[TrackFilter]) -> None:
        self._filters = list(filters)

    def process(self, tracks: List[Track], verbose: bool = False) -> List[Track]:
        """Применяет все фильтры слева направо и логирует каждый шаг."""
        del verbose
        current = list(tracks)
        for filt in self._filters:
            name = getattr(filt, "__name__", str(filt))
            current = filt(current)
            logger.debug("[%s] осталось треков: %d", name, len(current))
        logger.debug("[FINAL] Итоговый результат: %d треков", len(current))
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        return iter(self._filters)