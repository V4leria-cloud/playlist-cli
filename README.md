# playlist-cli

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
* **Группа:** <ИТ-7>
* **Репозиторий GitHub:** https://github.com/V4leria-cloud/playlist-cli