# playlist-cli
![Tests](https://github.com/V4leria-cloud/playlist-cli/actions/workflows/tests.yml/badge.svg)

Консольная утилита (CLI) для фильтрации, анализа и сбора статистики по музыкальным плейлистам на базе модульного пакета `playlistcli`.

## Вариант задания
* **Вариант ЛР № 8 / № 10:** Вариант 11 (`Closure_5` — «Музыкальная библиотека / Playlist Manager»).
* **Предметная область:** музыкальные треки и плейлисты.

## Обоснование формата входных данных
Для хранения входных и выходных данных выбран формат **`.json`**, так как каждый трек представляет собой структурированную запись с несколькими разнотипными полями (`title`, `genre`, `duration`, `bpm`).

## Структура проекта
```text
playlist-cli/
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
├── requirements.txt
├── main.py
├── data/
│   └── input.json
├── examples/
│   └── demo_usage.sh
├── src/
│   └── playlistcli/
│       ├── __init__.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── playlist.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

## Требования и установка
* **Python:** 3.10 или выше.
* **Зависимости:** внешние библиотеки не требуются (используется стандартная библиотека Python).

Установка пакета в режиме разработки:
```bash
pip install -e .
```

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу со списком треков |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` (`choices`) | Нет | `process` | Режим работы: `process`, `analyze` или `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный пошаговый вывод в консоль |
| `--genre` | — | `str` | Нет | `None` | Фильтр по музыкальному жанру (например, `Rock`) |
| `--max-seconds` | — | `int` | Нет | `None` | Максимальная длительность трека в секундах |
| `--bpm-range` | — | `int int` | Нет | `None` | Диапазон темпа треков в BPM (`MIN MAX`) |
| `--help` | `-h` | — | Нет | — | Вывод справки и примеров запуска |

### Показатели режима `stats`
1. Общее количество треков в плейлисте.
2. Список и количество уникальных жанров.
3. Суммарная длительность всех треков в секундах.
4. Минимальная и максимальная длительность трека.
5. Диапазон темпа (минимальный и максимальный BPM).

## Формат входного файла (`data/input.json`)
```json
[
  {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 354, "bpm": 72},
  {"title": "Play Date", "genre": "Pop", "duration": 179, "bpm": 123},
  {"title": "Animal I Have Become", "genre": "Rock", "duration": 231, "bpm": 122}
]
```

## Примеры запуска
```bash
# 1. Вывод справки
python main.py --help

# 2. Конвейерная фильтрация с подробным логом в консоль
python main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240 -v

# 3. Анализ плейлиста с сохранением истории операций
python main.py -i data/input.json --mode analyze --bpm-range 100 130 -v

# 4. Вывод сводной статистики по плейлисту
python main.py -i data/input.json --mode stats
```

## Запуск тестов
```bash
python -m unittest discover tests -v
```

---

## Отчёт о проверке

### 1. История Git (`git log --graph --oneline --all`)
```text
*   7603578 (HEAD -> main) merge: integrate CLI utility
|\
| * 162d104 (feature/cli) chore: add sample input dataset and usage examples
| * 25cc623 feat: add CLI interface and file IO with pathlib
|/
*   e855552 merge: integrate modular package and tests
|\
| * fe04e26 (feature/refactoring) test: add smoke tests for factories, decorators, analyzer and pipeline
| * a1be61c refactor: split LR8 playlist code into modular package
|/
* 4da3500 chore: initialize project structure withgitignore and license
```

### 2. Результаты модульных тестов (`python -m unittest discover tests -v`)
```text
test_call_len_and_history (test_analyzers.TestPlaylist.test_call_len_and_history) ... ok
test_empty_playlist_str (test_analyzers.TestPlaylist.test_empty_playlist_str) ... ok
test_count_calls_and_metadata (test_decorators.TestDecorators.test_count_calls_and_metadata) ... ok
test_retry_raises_after_attempts (test_decorators.TestDecorators.test_retry_raises_after_attempts) ... ok
test_bpm_and_pipeline (test_factories.TestFactories.test_bpm_and_pipeline) ... ok
test_duration_filter (test_factories.TestFactories.test_duration_filter) ... ok
test_genre_filter (test_factories.TestFactories.test_genre_filter) ... ok
test_pipeline_len_iter_and_process (test_pipeline.TestMusicPipeline.test_pipeline_len_iter_and_process) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.002s

OK
```

### 3. Проверка негативных сценариев и кодов возврата
```text
[Шаг 1] Фильтр 'filter_by_genre' -> осталось треков (4): ['Bohemian Rhapsody', 'Animal I Have Become', 'Never Too Late', 'Numb']
[Шаг 2] Фильтр 'filter_by_duration' -> осталось треков (3): ['Animal I Have Become', 'Never Too Late', 'Numb']
Код: 0

Ошибка: Входной файл не найден: data\missing.json
Код: 1

Ошибка: Указанный путь является директорией, а не файлом: data
Код: 1

Предупреждение: Файл пуст: data\empty.json. Продолжаем работу с пустым списком.
Предупреждение: Фильтры не заданы — возвращаю исходные данные без изменений.
Код: 0

Ошибка: Некорректный формат JSON в файле data\broken.json: Expecting property name enclosed in double quotes: line 1 column 3 (char 2)
Код: 3

Предупреждение: Фильтры не заданы — возвращаю исходные данные без изменений.
Ошибка: Ошибка записи файла Z:\nonexistent\out.json: [WinError 3] Системе не удается найти указанный путь: 'Z:\\'
Код: 2
```

### 4. Пример журнала `data/app.log`
```text
[2026-12-11 18:16:57] [INFO] Запуск playlist-cli v1.0.0 с аргументами: {'input': 'data/input.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': True, 'genre': 'Rock', 'max_seconds': 240, 'bpm_range': None}
[2026-12-11 18:16:57] [INFO] Загружен файл: data\input.json (записей: 6)
[2026-12-11 18:16:57] [INFO] Применён конвейер из 2 фильтров; итого треков: 3
[2026-12-11 18:16:57] [INFO] Результат сохранён в файл: data\output.json (записей: 3)
[2026-12-11 18:16:57] [INFO] Завершение работы с кодом 0
[2026-12-11 18:16:57] [INFO] Запуск playlist-cli v1.0.0 с аргументами: {'input': 'data/missing.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-11 18:16:57] [ERROR] Входной файл не найден: data\missing.json
[2026-12-11 18:16:57] [INFO] Завершение работы с кодом 1
[2026-12-11 18:16:58] [INFO] Запуск playlist-cli v1.0.0 с аргументами: {'input': 'data/', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-11 18:16:58] [ERROR] Указанный путь является директорией, а не файлом: data
```

## Автор и репозиторий
* **Автор:** Попова Валерия
* **Группа:** ИТ-7
* **Репозиторий GitHub:** https://github.com/V4leria-cloud/playlist-cli

## Лабораторная работа №11: Логирование, отладка и профилирование

### Этап 1. Структурированное логирование
### Логирование
- Добавлен модуль `src/playlistcli/logger.py` с функцией `setup_logging(log_file, verbose=False)` на базе стандартного модуля `logging` (корневой логгер `playlistcli`, очистка повторных обработчиков `logger.handlers.clear()`).
- Настроены два обработчика с единым форматтером `[%(asctime)s] [%(levelname)s] %(message)s` (`%Y-%m-%d %H:%M:%S`):
  - консольный `StreamHandler` — по умолчанию выводит уровень `INFO` и выше, а при передаче флага `-v`/`--verbose` переключается на `DEBUG`;
  - файловый `FileHandler` — пишет в `data/app.log` (режим дозаписи `"a"`, кодировка `utf-8`, уровень `DEBUG` независимо от `-v`).
- Используемые уровни логирования:
  - `DEBUG` — параметры запуска, добавленные фильтры, промежуточные шаги внутри `MusicPipeline.process()` и `mode_analyze()`, вызовы в `@log_calls`;
  - `INFO` — число загруженных и сохранённых треков, итоги режимов `analyze` и `stats`;
  - `WARNING` — пустой входной файл, запуск без фильтров, пустой плейлист в `stats`, повторные попытки в `@retry`;
  - `ERROR` — отсутствие файла, передача директории вместо файла, ошибки прав доступа и некорректный JSON.
- Вызовы `print()` и старая функция `write_log()` заменены на логгер в `main.py`, `src/playlistcli/decorators/tools.py` и `src/playlistcli/pipeline/processor.py`. Файл `data/app.log` исключён из Git через `.gitignore`.

### Отладка

#### Как запускать отладчик в VS Code
1. Открыть файл `bag_dlya_closure_5.py` в VS Code.
2. Поставить точки останова (breakpoints) кликом слева от нужных номеров строк (`31`, `39`, `47`, `55`, `113`, `123`, `160`) — появятся красные маркеры.
3. Нажать `F5` (или `Run -> Start Debugging`), выбрать `Python Debugger` -> `Python File`.
4. На каждой остановке проверять значения локальных переменных в панели `Variables -> Locals`.
5. Управлять выполнением клавишами `F10` (Step Over — выполнить текущую строку), `F11` (Step Into — войти внутрь функции), `F5` (Continue — перейти к следующей точке останова) и `Shift + F5` (Stop — завершить сессию).

### Профилирование

#### Команды для `cProfile` и `timeit` (Linux; на Windows используется `python`)
- `cProfile` + `pstats`:
  - `python3 -m cProfile -o profile.prof main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240`
  - `python3 -c "import pstats; s = pstats.Stats('profile.prof'); s.sort_stats('tottime').print_stats(5)"`
- `timeit` (`1000` треков, `200` прогонов `MusicPipeline.process`):
  - `python3 -c "import timeit, sys; sys.path.insert(0, 'src'); from playlistcli.factories import create_genre_filter, create_duration_filter, create_bpm_filter; from playlistcli.pipeline import MusicPipeline; tracks = [{'title': f'T{i}', 'genre': 'Rock' if i % 2 == 0 else 'Pop', 'duration': 180 + i % 90, 'bpm': 80 + i % 60} for i in range(1000)]; pipe = MusicPipeline([create_genre_filter('Rock'), create_duration_filter(240), create_bpm_filter(90, 130)]); print(round(timeit.timeit(lambda: pipe.process(tracks), number=200), 4), 'sec')"`
- Файлы профилирования (`*.prof`, `*.out`) исключены из Git через `.gitignore`.

### Этап 2. Отладка скрипта варианта `Closure_5` (`bag_dlya_closure_5.py`)
Проверка выполнена через точки останова (breakpoints) в отладчике VS Code (`F5`, `F10`, `F11`):

| № | Строка кода | Как проявляется | Как нашел (отладчик) | Как исправил |
| --- | --- | --- | --- | --- |
| 1 | строка 31, `create_genre_filter`: `return [t for t in tracks if t.get('genre', '') != genre]` | Возвращались все треки, кроме заданного жанра (`3` вместо `2`) | Точка останова на строке 31: в Variables видно сравнение `!= genre` | Заменено `!=` на `==` |
| 2 | строка 39, `create_duration_filter`: `return [t for t in tracks if t.get('length', 0) <= max_seconds]` | Проходили все `5` треков вместо `2` при `<= 200` | Точка останова на строке 39: `t.get('length', 0)` давал `0`, так как в словаре ключ `'duration'` | Заменён ключ `'length'` на `'duration'` |
| 3 | строка 47, `create_bpm_filter`: `return [t for t in tracks if min_bpm < t.get('bpm', 0) < max_bpm]` | Терялись граничные значения `60` и `128` (`3` трека вместо `5` в тестовом наборе) | Точка останова на строке 47: при границах `60` и `128` строгое `<` давало `False` | Заменены `<` на `<=` (`min_bpm <= t.get('bpm', 0) <= max_bpm`) |
| 4 | строка 55, `create_pipeline`: `selected = [filters[0], filters[-1]]` | Пропускался средний фильтр из списка | Точка останова на строке 55: в переменной `selected` оказались только `2` фильтра из `3` | Убрана срезка `selected`, цикл идёт по всем `for f in filters:` |
| 5 | строка 113, `Playlist.__init__`: `def __init__(self, tracks, history=[])` | Общая история операций у `playlist1` и `playlist2` | Точка останова на строке 113: у `playlist1._history` и `playlist2._history` общий список | Заменено на `history: Optional[List[str]] = None` с созданием нового списка |
| 6 | строка 123, `Playlist.__len__`: `return sum(t.get('duration', 0) for t in self._tracks)` | Возвращалась суммарная длительность (`1120`) вместо числа треков (`5`) | Точка останова на строке 123: суммировалось поле `'duration'` вместо длины списка | Заменено на `return len(self._tracks)` |
| 7 | строка 160, `MusicPipeline.process`: `return [t.get('title', '?') for t in current]` | Возвращался список названий (`str`) вместо словарей треков (`dict`) | Точка останова на строке 160: в `current` лежали словари, а возвращались строки | Заменено на `return current` |


### Этап 3. Профилирование (`cProfile` и `timeit`)

#### 3.1. Профилирование через `cProfile` (выполнено, результаты приложены)
Команды запуска (Linux; на Windows используется `python` вместо `python3`):
```bash
python3 -m cProfile -o profile.prof main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240
python3 -c "import pstats; s = pstats.Stats('profile.prof'); s.sort_stats('tottime').print_stats(5)"
```
Приложенный результат: `20701 function calls (20151 primitive calls) in 0.557 seconds`. Основное время заняли служебные операции запуска интерпретатора, импорта модулей и вывода в поток консоли/файла, тогда как сама фильтрация 6 треков из `data/input.json` занимает доли миллисекунды.

#### 3.2. Профилирование через `timeit` (выполнено, результаты приложены)
Команда точечного замера функции `MusicPipeline.process` с 3 фильтрами на синтетическом списке из `1000` треков (`200` прогонов без учёта старта Python):
```bash
python3 -c "import timeit, sys; sys.path.insert(0, 'src'); from playlistcli.factories import create_genre_filter, create_duration_filter, create_bpm_filter; from playlistcli.pipeline import MusicPipeline; tracks = [{'title': f'T{i}', 'genre': 'Rock' if i % 2 == 0 else 'Pop', 'duration': 180 + i % 90, 'bpm': 80 + i % 60} for i in range(1000)]; pipe = MusicPipeline([create_genre_filter('Rock'), create_duration_filter(240), create_bpm_filter(90, 130)]); print(round(timeit.timeit(lambda: pipe.process(tracks), number=200), 4), 'sec')"
```
Приложенный результат: `0.0713 sec` за `200` прогонов (около `0.36` мс на один полный проход по `1000` трекам).

#### 3.3. Отчёт о профилировании с рекомендациями

##### 1. Топ-5 функций по времени выполнения (`tottime`, из `cProfile`)
1. `nt.get_terminal_size` — опрос размера окна терминала при инициализации `StreamHandler` и `argparse`.
2. `_imp.create_dynamic` — загрузка динамических расширений стандартной библиотеки при запуске Python.
3. `builtins.exec` — выполнение байткода импортируемых модулей.
4. `write` (потоки консоли и файла) — запись отформатированных строк журнала.
5. Служебные операции файлового ввода-вывода при чтении модулей и JSON.

##### 2. Сравнение времени выполнения разных режимов (`process`, `analyze`, `stats`)
Среднее время одного полного запуска CLI (`timeit`, `5` прогонов на `data/input.json`):

| Режим | Среднее время запуска | Что выполняется |
| --- | --- | --- |
| `process` | `0.3931 sec` | Прогон треков через `MusicPipeline` и запись `data/output.json` |
| `analyze` | `0.3892 sec` | Применение фильтров через `Playlist`, вывод истории операций и запись `data/output.json` |
| `stats` | `0.3811 sec` | Расчёт сводной статистики без записи выходного файла |

Команда замера (Linux):
```bash
python3 -c "import timeit, subprocess, sys; [print(m, round(timeit.timeit(lambda mode=m: subprocess.run([sys.executable, 'main.py', '-i', 'data/input.json', '-o', 'data/output.json', '--mode', mode], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), number=5) / 5, 4), 'sec') for m in ('process', 'analyze', 'stats')]"
```

##### 3. Рекомендации по оптимизации
- На больших объёмах данных (десятки тысяч треков) выгоднее объединять условия фильтрации в один проход или генератор вместо создания нового промежуточного списка на каждом шаге конвейера `MusicPipeline`.
- В часто вызываемых участках предпочтительнее ленивое форматирование `logger.debug("...", arg)` вместо f-строк, чтобы не собирать текст отладочных сообщений при выключенном флаге `-v`.


### Команды для запуска (Linux)

```bash
# 1. Проверка, что в src/ не осталось print(
grep -rn "print(" src/

# 2. Справка CLI и запуск всех режимов (без -v и с -v)
python3 main.py --help
python3 main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240
python3 main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240 -v
python3 main.py -i data/input.json --mode analyze --bpm-range 100 130
python3 main.py -i data/input.json --mode analyze --bpm-range 100 130 -v
python3 main.py -i data/input.json --mode stats
python3 main.py -i data/input.json --mode stats -v

# 3. Модульные тесты и исправленный скрипт Closure_5 (Linux)
python3 -m unittest discover tests -v
python3 bag_dlya_closure_5.py

# 3. Модульные тесты и исправленный скрипт Closure_5 (Windows)
python -m unittest discover tests -v
python bag_dlya_closure_5.py

# 4. Проверка кодов возврата (1, 1, 0, 3, 2) и журнала data/app.log (Linux)
python3 main.py -i data/missing.json; echo "Код: $?"
python3 main.py -i data/; echo "Код: $?"
: > data/empty.json && python3 main.py -i data/empty.json; echo "Код: $?"
printf "{ broken json\n" > data/broken.json && python3 main.py -i data/broken.json; echo "Код: $?"
python3 main.py -i data/input.json -o /root/out.json; echo "Код: $?"
tail -n 15 data/app.log
grep -E "\[(ERROR|WARNING|DEBUG|INFO)\]" data/app.log | tail -n 15

# 4. Проверка кодов возврата (1, 1, 0, 3, 2) и журнала data/app.log (Windows)
python main.py -i data/missing.json; Write-Host "Код: $LASTEXITCODE"
python main.py -i data/; Write-Host "Код: $LASTEXITCODE"
Set-Content -Path data/empty.json -Value "" -NoNewline; python main.py -i data/empty.json; Write-Host "Код: $LASTEXITCODE"
Set-Content -Path data/broken.json -Value "{ broken json" -Encoding utf8; python main.py -i data/broken.json; Write-Host "Код: $LASTEXITCODE"
python main.py -i data/input.json -o Z:\nonexistent\out.json; Write-Host "Код: $LASTEXITCODE"
Get-Content data/app.log -Tail 15

# 5. Профилирование 3.1 (cProfile + pstats)
python3 -m cProfile -o profile.prof main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240
python3 -c "import pstats; s = pstats.Stats('profile.prof'); s.sort_stats('tottime').print_stats(5)"

# 6. Профилирование 3.2 (timeit на 1000 треков, 200 прогонов)
python3 -c "import timeit, sys; sys.path.insert(0, 'src'); from playlistcli.factories import create_genre_filter, create_duration_filter, create_bpm_filter; from playlistcli.pipeline import MusicPipeline; tracks = [{'title': f'T{i}', 'genre': 'Rock' if i % 2 == 0 else 'Pop', 'duration': 180 + i % 90, 'bpm': 80 + i % 60} for i in range(1000)]; pipe = MusicPipeline([create_genre_filter('Rock'), create_duration_filter(240), create_bpm_filter(90, 130)]); print(round(timeit.timeit(lambda: pipe.process(tracks), number=200), 4), 'sec')"

# 7. История коммитов и веток Git
git log --graph --oneline --all
```
## Лабораторная работа №12: Модульное тестирование и покрытие кода

### Тестирование

Набор из **32 модульных и интеграционных тестов** на фреймворке `pytest` размещён в каталоге `tests/`:

- `tests/test_factories.py` — тесты фабрик фильтров (`create_genre_filter`, `create_duration_filter`, `create_bpm_filter`, `create_pipeline`) с использованием `@pytest.fixture` и `@pytest.mark.parametrize` (12 тестов);
- `tests/test_decorators.py` — тесты декораторов `@log_calls`, `@count_calls`, `@retry` и сохранения метаданных `functools.wraps` (5 тестов);
- `tests/test_analyzers.py` — тесты класса-анализатора `Playlist` (`__len__`, `__call__`, `__str__`, `history()`) (4 теста);
- `tests/test_pipeline.py` — тесты класса-конвейера `MusicPipeline` (`process()`, `__len__`, `__iter__`) (3 теста);
- `tests/test_edge_cases.py` — тесты граничных случаев, проверки исключений через `pytest.raises`, логгера (`setup_logging`) и кодов возврата CLI `0 / 1 / 2 / 3` (8 тестов).

Команда запуска тестов:

```bash
pytest tests/ -v
python3 -m pytest tests/ -v
```

*(На Linux при необходимости используется `python3 -m pytest tests/ -v`.)*

### Покрытие кода

Команды для замера покрытия кода и генерации HTML-отчёта:

```bash
coverage run --source=src/playlistcli -m pytest tests/ -v
python3 -m coverage run --source=src/playlistcli -m pytest tests/ -v
python3 -m coverage report -m
coverage report -m
python3 -m coverage html
coverage html
```

*(На Linux при необходимости используется `python3 -m coverage ...`.)*

**Результат покрытия:**

- Пройдено тестов: **35 из 35 (`35 passed`)**.
- Общее покрытие пакета `src/playlistcli/` составляет **99% (136 из 137 строк)**, что превышает обязательный порог в 70% и бонусный порог в 90%.
- Подробный вывод `coverage report` и анализ единственной непокрытой строки (защитная заглушка `return None` в `@retry`) приведены в файле [REPORT_COVERAGE.md](REPORT_COVERAGE.md).

### Запуск бонусных тестов (логгер и CLI)

```bash
# Тесты логгера (переключение уровней INFO / DEBUG при --verbose)
python3 -m pytest tests/test_edge_cases.py -v -k "logger"

# Интеграционные тесты CLI (проверка кодов возврата 0, 1, 2, 3)
python3 -m pytest tests/test_edge_cases.py -v -k "cli"

# Запуск всех бонусных тестов (логгер + CLI) одной командой
python3 -m pytest tests/test_edge_cases.py -v -k "logger or cli"
```