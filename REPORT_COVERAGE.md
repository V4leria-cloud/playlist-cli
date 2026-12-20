# Отчёт о покрытии кода тестами (ЛР № 12)

## Результаты запуска `coverage report`

```text
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
src/playlistcli/__init__.py                  4      0   100%
src/playlistcli/analyzers/__init__.py        2      0   100%
src/playlistcli/analyzers/playlist.py       25      0   100%
src/playlistcli/decorators/__init__.py       2      0   100%
src/playlistcli/decorators/tools.py         34      1    97%   58
src/playlistcli/factories/__init__.py        2      0   100%
src/playlistcli/factories/filters.py        27      0   100%
src/playlistcli/logger.py                   18      0   100%
src/playlistcli/pipeline/__init__.py         2      0   100%
src/playlistcli/pipeline/processor.py       21      0   100%
----------------------------------------------------------------------
TOTAL                                      137      1    99%
```

## Анализ непокрытых строк

- **Общее покрытие пакета `src/playlistcli/` составляет 99% (136 из 137 строк)**, что превышает обязательный порог в 70% и бонусный порог в 90%.
- **Единственная непокрытая строка (`src/playlistcli/decorators/tools.py`, строка 58 — `return None`)** находится в декораторе `@retry(times=...)` сразу после условного блока `if last_exception is not None: raise last_exception`. При любом положительном количестве попыток (`times >= 1`), если ни одна попытка не увенчалась успехом (все попытки вызвать функцию провалились), то декоратор всегда выбрасывает пойманную ошибку строкой выше (`raise last_exception`), поэтому до строки 58 выполнение программы никогда не доходит. Она нужна только как формальная заглушка для проверки типов, и покрывать её тестом не нужно.

## Разработка по TDD (цикл «Красный → Зелёный → Рефакторинг»)

Новая фабрика `create_title_filter(substring)` реализована по методологии TDD:
1. **Красный (Red):** в `tests/test_factories.py` добавлен тест `test_title_filter_finds_tracks_case_insensitive` до создания самой функции; запуск `pytest` завершился ошибкой `ImportError: cannot import name 'create_title_filter'`.
2. **Зелёный (Green):** в `src/playlistcli/factories/filters.py` добавлена функция `create_title_filter` и её экспорт в `src/playlistcli/factories/__init__.py`; повторный запуск `pytest` прошёл успешно (`33 passed`).
3. **Рефакторинг (Refactor):** тест переведён на `@pytest.mark.parametrize` с тремя наборами данных (`"rhapsody"`, `"late"`, `"unknown"`), итоговый прогон — `35 passed`, покрытие пакета сохранилось на уровне **99%**.