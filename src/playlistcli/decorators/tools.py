"""Декораторы для логирования, подсчёта вызовов и повтора при ошибках."""

import functools
from typing import Any, Callable, Optional, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

def log_calls(func: F) -> F:
    """Выводит в консоль имя функции, аргументы и результат её вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_list = [repr(a) for a in args]
        kwargs_list = [f"{k}={v!r}" for k, v in kwargs.items()]
        all_args = ", ".join(args_list + kwargs_list)
        print(f"[LOG] Вызов '{func.__name__}' с аргументами ({all_args})")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result!r}")
        return result
    return wrapper  # type: ignore[return-value]

def count_calls(func: F) -> F:
    """Считает количество вызовов декорированной функции в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]

def retry(times: int = 3) -> Callable[[F], F]:
    """Повторяет вызов функции до times раз при возникновении исключения."""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Optional[Exception] = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt}/{times} для '{func.__name__}' не удалась: {e}")
            if last_exception is not None:
                raise last_exception
            return None
        return wrapper  # type: ignore[return-value]
    return decorator