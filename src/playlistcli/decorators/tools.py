"""Декораторы для логирования, подсчёта вызовов и повторных попыток."""

import functools
import logging
from typing import Any, Callable, Optional

logger = logging.getLogger("playlistcli.decorators")

def log_calls(func: Callable) -> Callable:
    """Логирует вызов функции и её результат на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        logger.debug(
            "[LOG] %s(args=%s, kwargs=%s) -> %s",
            func.__name__,
            args,
            kwargs,
            result,
        )
        return result

    return wrapper

def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов декорируемой функции."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable:
    """Повторяет вызов функции до times раз при возникновении исключения."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Optional[Exception] = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    logger.warning(
                        "[RETRY] Попытка %d/%d для %s не удалась: %s",
                        attempt + 1,
                        times,
                        func.__name__,
                        exc,
                    )
            if last_exception is not None:
                raise last_exception
            return None

        return wrapper

    return decorator