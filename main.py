"""CLI-утилита для фильтрации и анализа музыкальных плейлистов. Связь терминала и пакета playlistcli"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from playlistcli import MusicPipeline, Playlist, __version__
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]
LOG_PATH = Path("data") / "app.log"

def write_log(level: str, message: str) -> None:
    """Записывает строку в журнал data/app.log в режиме дозаписи."""
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}\n"
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError:
        pass

def load_data(file_path: Path) -> Tuple[List[Track], int]:
    """Читает и валидирует входной JSON-файл. Возвращает (данные, код_ошибки)."""
    if not file_path.exists():
        msg = f"Входной файл не найден: {file_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 1

    if file_path.is_dir():
        msg = f"Указанный путь является директорией, а не файлом: {file_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 1

    try:
        raw_text = file_path.read_text(encoding="utf-8")
    except PermissionError:
        msg = f"Нет прав на чтение файла: {file_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 1
    except OSError as err:
        msg = f"Ошибка чтения файла {file_path}: {err}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 1

    if not raw_text.strip():
        msg = f"Файл пуст: {file_path}. Продолжаем работу с пустым списком."
        print(f"Предупреждение: {msg}")
        write_log("WARNING", msg)
        return [], 0

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as err:
        msg = f"Некорректный формат JSON в файле {file_path}: {err}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 3

    if not isinstance(data, list):
        msg = f"Ожидался JSON-массив треков в файле {file_path}."
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return [], 3

    write_log("INFO", f"Загружен файл: {file_path} (записей: {len(data)})")
    return data, 0

def save_data(file_path: Path, data: List[Track]) -> int:
    """Сохраняет результат в выходной JSON-файл. Возвращает код выхода."""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(data, ensure_ascii=False, indent=2)
        file_path.write_text(content, encoding="utf-8")
    except PermissionError:
        msg = f"Нет прав на запись в путь: {file_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2
    except OSError as err:
        msg = f"Ошибка записи файла {file_path}: {err}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2

    write_log("INFO", f"Результат сохранён в файл: {file_path} (записей: {len(data)})")
    return 0

"""Сборка фильтров, 4 функции отвечающие за обработку треков"""
def build_filters(args: argparse.Namespace) -> List[TrackFilter]:
    """Собирает список функций-фильтров на основе аргументов CLI, вызов нужных фабрик и сборка их в список"""
    filters: List[TrackFilter] = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_seconds is not None:
        filters.append(create_duration_filter(args.max_seconds))
    if args.bpm_range is not None:
        min_bpm, max_bpm = args.bpm_range
        filters.append(create_bpm_filter(min_bpm, max_bpm))
    return filters

def mode_process(data: List[Track], args: argparse.Namespace) -> List[Track]:
    """Режим process: прогоняет треки через MusicPipeline."""
    filters = build_filters(args)
    if not filters:
        msg = "Фильтры не заданы — возвращаю исходные данные без изменений."
        print(f"Предупреждение: {msg}")
        write_log("WARNING", msg)
        return data

    pipeline = MusicPipeline(filters)
    result = pipeline.process(data, verbose=args.verbose)
    write_log(
        "INFO",
        f"Применён конвейер из {len(pipeline)} фильтров; итого треков: {len(result)}",
    )
    return result

def mode_analyze(data: List[Track], args: argparse.Namespace) -> List[Track]:
    """Режим analyze: применяет фильтры через класс Playlist к его объектам и выводит историю."""
    playlist = Playlist(data)
    filters = build_filters(args)
    if not filters:
        msg = "Фильтры не заданы — анализ выполняется на исходном плейлисте."
        print(f"Предупреждение: {msg}")
        write_log("WARNING", msg)
    else:
        for f in filters:
            playlist(f)
            write_log("INFO", f"Применён фильтр '{f.__name__}', осталось треков: {len(playlist)}")
            if args.verbose:
                print(f"[ANALYZE] После '{f.__name__}': {playlist}")

    print(f"Состояние плейлиста: {playlist}")
    print(f"Всего треков: {len(playlist)}")
    print(f"История операций: {playlist.history()}")
    return playlist.tracks

def mode_stats(data: List[Track]) -> None:
    """Режим stats: выводит сводную статистику по плейлисту."""
    playlist = Playlist(data)
    total = len(playlist)
    print(f"=== Статистика плейлиста (треков: {total}) ===")
    if total == 0:
        print("Плейлист пуст, статистика недоступна.")
        write_log("INFO", "Выведена статистика для пустого плейлиста")
        return

    genres = sorted({str(t.get("genre", "Неизвестно")) for t in data})
    durations = [int(t.get("duration", 0)) for t in data]
    bpms = [int(t.get("bpm", 0)) for t in data]

    print(f"Уникальные жанры ({len(genres)}): {', '.join(genres)}")
    print(f"Суммарная длительность: {sum(durations)} сек.")
    print(f"Длительность (мин / макс): {min(durations)} сек. / {max(durations)} сек.")
    print(f"Диапазон темпа (BPM): {min(bpms)} – {max(bpms)}")
    write_log("INFO", f"Сформирована статистика по {total} трекам")

def parse_args() -> argparse.Namespace:
    """Настраивает и разбирает аргументы командной строки."""
    """Настройка модуля argparse, чтобы программа понимала флаги из терминала"""
    parser = argparse.ArgumentParser(
        prog="playlist-cli",
        description="CLI-утилита для фильтрации и анализа музыкальной библиотеки.",
        epilog=(
            "Примеры запуска:\n"
            "  python main.py -i data/input.json -o data/output.json --genre Rock -v\n"
            "  python main.py -i data/input.json --mode analyze --max-seconds 240\n"
            "  python main.py -i data/input.json --mode stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input",
        required=True,
        type=str,
        help="Путь к входному JSON-файлу со списком треков (обязательный)",
    )
    parser.add_argument(
        "-o", "--output",
        default="data/output.json",
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json)",
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        type=str,
        help="Режим работы утилиты: process, analyze или stats (по умолчанию: process)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Включить подробный пошаговый вывод в консоль",
    )
    parser.add_argument(
        "--genre",
        default=None,
        type=str,
        help="Фильтр по жанру трека (например, Rock или Pop)",
    )
    parser.add_argument(
        "--max-seconds",
        default=None,
        type=int,
        help="Максимальная длительность трека в секундах (включительно)",
    )
    parser.add_argument(
        "--bpm-range",
        nargs=2,
        metavar=("MIN_BPM", "MAX_BPM"),
        default=None,
        type=int,
        help="Диапазон темпа треков в BPM: два целых числа (например, --bpm-range 100 130)",
    )
    return parser.parse_args()

def main() -> int:
    """Точка входа CLI-приложения, связывает все шаги в единый сценарий."""
    """Разбор аргументов через parse_args()"""
    args = parse_args()
    write_log("INFO", f"Запуск playlist-cli v{__version__} с аргументами: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)
    """Чтение входного файла."""
    data, load_code = load_data(input_path)
    if load_code != 0:
        write_log("INFO", f"Завершение работы с кодом {load_code}")
        return load_code
    """Запуск нужного режима (stats, analyze или process)"""
    if args.mode == "stats":
        mode_stats(data)
        write_log("INFO", "Завершение работы с кодом 0")
        return 0

    if args.mode == "analyze":
        processed = mode_analyze(data, args)
    else:
        processed = mode_process(data, args)
    """Сохранение результата (stats выводит статистику на экран)"""
    save_code = save_data(output_path, processed)
    write_log("INFO", f"Завершение работы с кодом {save_code}")
    return save_code

if __name__ == "__main__":
    sys.exit(main())