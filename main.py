"""CLI-утилита для фильтрации и анализа музыкальных плейлистов."""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from playlistcli import MusicPipeline, Playlist, __version__
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)
from playlistcli.logger import setup_logging

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]
LOG_PATH = Path("data") / "app.log"

def load_data(
    file_path: Path,
    logger: logging.Logger,
) -> Tuple[Optional[List[Track]], int]:
    """Читает и валидирует входной JSON-файл со списком треков."""
    if not file_path.exists():
        logger.error(f"Входной файл не найден: {file_path}")
        return None, 1

    if file_path.is_dir():
        logger.error(f"Указанный путь является директорией, а не файлом: {file_path}")
        return None, 1

    try:
        raw_text = file_path.read_text(encoding="utf-8")
    except PermissionError:
        logger.error(f"Нет прав на чтение файла: {file_path}")
        return None, 1
    except OSError as err:
        logger.error(f"Ошибка чтения файла {file_path}: {err}")
        return None, 1

    if not raw_text.strip():
        logger.warning(f"Файл пуст: {file_path}. Продолжаем работу с пустым списком.")
        return [], 0

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as err:
        logger.error(f"Некорректный формат JSON в файле {file_path}: {err}")
        return None, 3

    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        logger.error(
            f"Неверная структура данных в {file_path}: ожидается JSON-массив объектов."
        )
        return None, 3

    logger.info(f"Загружено треков: {len(data)} из {file_path}")
    return data, 0

def save_data(
    file_path: Path,
    data: List[Track],
    logger: logging.Logger,
) -> int:
    """Сохраняет обработанный список треков в выходной JSON-файл."""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(data, ensure_ascii=False, indent=2)
        file_path.write_text(content, encoding="utf-8")
    except PermissionError:
        logger.error(f"Нет прав на запись в путь: {file_path}")
        return 2
    except OSError as err:
        logger.error(f"Ошибка записи файла {file_path}: {err}")
        return 2

    logger.info(f"Сохранено треков: {len(data)} в {file_path}")
    return 0

"""Сборка фильтров, 4 функции отвечающие за обработку треков"""
def build_filters(
    args: argparse.Namespace,
    logger: logging.Logger,
) -> List[TrackFilter]:
    """Собирает список функций-фильтров на основе аргументов CLI, вызов нужных фабрик и сборка их в список"""
    filters: List[TrackFilter] = []

    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
        logger.debug(f"Добавлен фильтр по жанру: {args.genre}")

    if args.max_seconds is not None:
        filters.append(create_duration_filter(args.max_seconds))
        logger.debug(f"Добавлен фильтр по длительности: <= {args.max_seconds} сек")

    if args.bpm_range is not None:
        min_bpm, max_bpm = args.bpm_range
        filters.append(create_bpm_filter(min_bpm, max_bpm))
        logger.debug(f"Добавлен фильтр по BPM: {min_bpm}-{max_bpm}")

    if not filters:
        logger.warning("Фильтры не заданы — возвращаю исходные данные без изменений.")

    return filters

def mode_process(
    data: List[Track],
    args: argparse.Namespace,
    logger: logging.Logger,
) -> List[Track]:
    """Режим process: режим конвейерной обработки треков через MusicPipeline (прогоняет треки через конвейер)."""
    filters = build_filters(args, logger)
    pipeline = MusicPipeline(filters)
    result = pipeline.process(data)
    logger.debug(f"Конвейер завершён, итоговое число треков: {len(result)}")
    return result

def mode_analyze(
    data: List[Track],
    args: argparse.Namespace,
    logger: logging.Logger,
) -> List[Track]:
    """Режим analyze: применяет фильтры через класс Playlist к его объектам и выводит историю операций."""
    filters = build_filters(args, logger)
    playlist = Playlist(data)
    for filter_func in filters:
        playlist(filter_func)
        logger.debug(
            f"Применён фильтр '{getattr(filter_func, '__name__', filter_func)}', "
            f"осталось: {len(playlist)}"
        )

    logger.info(str(playlist))
    logger.info(f"История операций: {playlist.history()}")
    return playlist.tracks

def mode_stats(data: List[Track], logger: logging.Logger) -> None:
    """Режим stats: выводит сводную статистику по плейлисту."""
    if not data:
        logger.warning("Плейлист пуст: статистика не может быть рассчитана.")
        return

    genres = sorted({str(t.get("genre", "unknown")) for t in data})
    durations = [int(t.get("duration", 0)) for t in data]
    bpms = [int(t.get("bpm", 0)) for t in data]

    logger.info(f"Всего треков: {len(data)}")
    logger.info(f"Уникальных жанров ({len(genres)}): {', '.join(genres)}")
    logger.info(f"Суммарная длительность: {sum(durations)} сек.")
    logger.info(f"Мин/макс длительность: {min(durations)} сек. / {max(durations)} сек.")
    logger.info(f"Диапазон темпа (BPM): {min(bpms)} - {max(bpms)}")

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Настраивает и разбирает аргументы командной строки.
    Настройка модуля argparse, чтобы программа понимала флаги из терминала"""
    parser = argparse.ArgumentParser(
        prog="playlist-cli",
        description="Консольная утилита для фильтрации и анализа плейлистов.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному JSON-файлу со списком треков",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.json",
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы утилиты: process, analyze или stats",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод уровня DEBUG в консоль",
    )
    parser.add_argument(
        "--genre",
        default=None,
        help="Фильтр по музыкальному жанру",
    )
    parser.add_argument(
        "--max-seconds",
        type=int,
        default=None,
        help="Максимальная длительность трека в секундах",
    )
    parser.add_argument(
        "--bpm-range",
        type=int,
        nargs=2,
        metavar=("MIN_BPM", "MAX_BPM"),
        default=None,
        help="Диапазон темпа треков в BPM (MIN MAX)",
    )
    return parser.parse_args(argv)

def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа CLI-приложения, связывает все шаги в единый сценарий.
    Разбор аргументов через parse_args()"""
    args = parse_args(argv)
    logger = setup_logging(LOG_PATH, verbose=args.verbose)
    logger.debug(
        f"Запуск playlist-cli v{__version__} в режиме '{args.mode}' "
        f"(verbose={args.verbose})"
    )

    input_path = Path(args.input)
    output_path = Path(args.output)

    data, load_code = load_data(input_path, logger)
    if load_code != 0 or data is None:
        return load_code

    if args.mode == "stats":
        mode_stats(data, logger)
        return 0

    if args.mode == "analyze":
        processed = mode_analyze(data, args, logger)
    else:
        processed = mode_process(data, args, logger)

    return save_data(output_path, processed, logger)

if __name__ == "__main__":
    sys.exit(main())