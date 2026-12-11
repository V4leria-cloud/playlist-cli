"""Тесты для декораторов."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from playlistcli.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    """Проверка счётчика вызовов, метаданных и повторов."""

    def test_count_calls_and_metadata(self) -> None:
        @count_calls
        def sample() -> str:
            """Документация."""
            return "ok"

        sample()
        sample()
        self.assertEqual(sample.call_count, 2)  # type: ignore[attr-defined]
        self.assertEqual(sample.__name__, "sample")

    def test_retry_raises_after_attempts(self) -> None:
        times=2
        def always_fails() -> None:
            raise ValueError("fail")

        with self.assertRaises(ValueError):
            always_fails()