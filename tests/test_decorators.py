"""Тесты для декораторов."""

import logging
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.decorators import count_calls, log_calls, retry

def test_log_calls_writes_debug_log_and_returns_value(caplog):
    """Проверяет декоратор @log_calls через встроенную фикстуру caplog.
    Зачем: убедиться, что декоратор записывает вызов функции подсчёта длительности
    и её результат в лог на уровне DEBUG, не искажая возвращаемое значение.
    """

    @log_calls
    def total_duration(first_sec: int, second_sec: int) -> int:
        return first_sec + second_sec

    with caplog.at_level(logging.DEBUG, logger="playlistcli.decorators"):
        res = total_duration(354, 179)

    assert res == 533
    assert any(
        "[LOG] total_duration" in r.message and "-> 533" in r.message
        for r in caplog.records
    )

def test_count_calls_tracks_separate_counters():
    """Проверяет счётчик вызовов @count_calls и независимость между функциями.
    Зачем: убедиться, что атрибут .call_count увеличивается при каждом вызове
    и у функций загрузки Rock- и Pop-треков ведутся разные независимые счётчики.
    """

    @count_calls
    def load_rock_track() -> str:
        return "Numb"

    @count_calls
    def load_pop_track() -> str:
        return "Play Date"

    load_rock_track()
    load_rock_track()
    load_pop_track()
    assert load_rock_track.call_count == 2  # type: ignore[attr-defined]
    assert load_pop_track.call_count == 1  # type: ignore[attr-defined]

def test_retry_succeeds_after_temporary_errors():
    """Проверяет успешное восстановление @retry при временных сетевых сбоях.
    Зачем: имитирует нестабильную загрузку трека 'Animal I Have Become' —
    первые 2 попытки падают с ConnectionError, а 3-я успешно возвращает название.
    """
    calls = 0

    @retry(times=3)
    def fetch_track_from_server() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise ConnectionError("Сервер стриминга временно недоступен")
        return "Animal I Have Become"

    assert fetch_track_from_server() == "Animal I Have Become"
    assert calls == 3

def test_retry_reraises_exception_after_all_attempts():
    """Проверяет проброс исключения из @retry, когда все попытки исчерпаны.
    Зачем: если трек недоступен на всех 2 попытках, декоратор обязан
    выбросить последнее исключение ConnectionError наружу.
    """
    calls = 0

    @retry(times=2)
    def download_unavailable_track() -> None:
        nonlocal calls
        calls += 1
        raise ConnectionError("Трек недоступен")

    with pytest.raises(ConnectionError, match="Трек недоступен"):
        download_unavailable_track()
    assert calls == 2

def test_decorators_preserve_name_and_docstring():
    """Проверяет сохранение метаданных __name__ и __doc__ через @functools.wraps.
    Зачем: при навешивании сразу трёх декораторов имя и документация
    исходной функции analyze_playlist не должны подменяться на 'wrapper'.
    """

    @log_calls
    @count_calls
    @retry(times=2)
    def analyze_playlist() -> None:
        """Анализирует параметры треков в плейлисте."""
    assert analyze_playlist.__name__ == "analyze_playlist"
    assert analyze_playlist.__doc__ == "Анализирует параметры треков в плейлисте."