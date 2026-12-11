"""Конвейер последовательной обработки треков."""

from typing import Any, Callable, Dict, Iterator, List

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]

class MusicPipeline:
    """Последовательно применяет список фильтров к трекам."""

    def __init__(self, filters: List[TrackFilter]) -> None:
        self._filters: List[TrackFilter] = list(filters)

    def process(self, tracks: List[Track], verbose: bool = True) -> List[Track]:
        """Применяет все фильтры по очереди и при verbose=True логирует шаги."""
        current = list(tracks)
        for step, filter_func in enumerate(self._filters, start=1):
            current = filter_func(current)
            if verbose:
                titles = [t.get("title", "Без названия") for t in current]
                print(
                    f"[Шаг {step}] Фильтр '{filter_func.__name__}' -> "
                    f"осталось треков ({len(current)}): {titles}"
                )
        return current

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        """Возвращает итератор по функциям-фильтрам."""
        return iter(self._filters)