"""Тесты для декораторов."""

import logging
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from playlistcli.decorators import count_calls, log_calls, retry

def test_log_calls_writes_debug_log_and_returns_value(caplog):
    @log_calls
    def add(x: int, y: int) -> int:
        return x + y

    with caplog.at_level(logging.DEBUG, logger="playlistcli.decorators"):
        res = add(2, 5)

    assert res == 7
    assert any("[LOG] add" in r.message and "-> 7" in r.message for r in caplog.records)

def test_count_calls_tracks_separate_counters():
    @count_calls
    def alpha() -> int:
        return 1

    @count_calls
    def beta() -> int:
        return 2

    alpha()
    alpha()
    beta()
    assert alpha.call_count == 2  # type: ignore[attr-defined]
    assert beta.call_count == 1  # type: ignore[attr-defined]

def test_retry_succeeds_after_temporary_errors():
    calls = 0

    @retry(times=3)
    def unstable() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise ValueError("fail")
        return "done"

    assert unstable() == "done"
    assert calls == 3

def test_retry_reraises_exception_after_all_attempts():
    calls = 0

    @retry(times=2)
    def broken() -> None:
        nonlocal calls
        calls += 1
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        broken()
    assert calls == 2

def test_decorators_preserve_name_and_docstring():
    @log_calls
    @count_calls
    @retry(times=2)
    def target() -> None:
        """Sample doc."""

    assert target.__name__ == "target"
    assert target.__doc__ == "Sample doc."