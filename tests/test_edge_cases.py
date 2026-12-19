"""Тесты граничных случаев, исключений, логгера и CLI."""

import json
import logging
import subprocess
import sys
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "src"))

import main as cli_main
from playlistcli.analyzers import Playlist
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)
from playlistcli.logger import setup_logging

def test_empty_playlist_str_and_empty_filter_result():
    empty_pl = Playlist([])
    assert str(empty_pl) == "Playlist (0 треков): пуст"
    assert create_genre_filter("Metal")([{"title": "Play Date", "genre": "Pop"}]) == []

def test_missing_dict_keys_use_defaults_without_key_error():
    incomplete = [{"title": "Unknown"}]
    assert create_genre_filter("Rock")(incomplete) == []
    assert create_duration_filter(0)(incomplete) == incomplete
    assert create_bpm_filter(0, 0)(incomplete) == incomplete

def test_single_item_and_boundary_values_pass_filters():
    single = [{"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110}]
    assert len(create_duration_filter(185)(single)) == 1
    assert len(create_bpm_filter(110, 110)(single)) == 1

def test_missing_file_raises_file_not_found_and_cli_exit_code_1(tmp_path):
    missing = tmp_path / "absent.json"
    with pytest.raises(FileNotFoundError):
        missing.read_text(encoding="utf-8")

    code = cli_main.main(["-i", str(missing), "-o", str(tmp_path / "out.json")])
    assert code == 1

def test_invalid_json_raises_decode_error_and_cli_exit_code_3(tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_text("{ invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        json.loads(broken.read_text(encoding="utf-8"))

    code = cli_main.main(["-i", str(broken), "-o", str(tmp_path / "out.json")])
    assert code == 3

def test_logger_switches_console_level_with_verbose(tmp_path):
    log_file = tmp_path / "test.log"

    info_logger = setup_logging(log_file, verbose=False)
    assert info_logger.handlers[0].level == logging.INFO
    assert info_logger.handlers[1].level == logging.DEBUG

    debug_logger = setup_logging(log_file, verbose=True)
    assert debug_logger.handlers[0].level == logging.DEBUG

def test_cli_subprocess_exit_codes_0_and_2(tmp_path):
    src_file = tmp_path / "tracks.json"
    out_file = tmp_path / "out.json"
    src_file.write_text(
        json.dumps([{"title": "Numb", "genre": "Rock", "duration": 185, "bpm": 110}]),
        encoding="utf-8",
    )

    ok_proc = subprocess.run(
        [
            sys.executable,
            str(ROOT_DIR / "main.py"),
            "-i",
            str(src_file),
            "-o",
            str(out_file),
            "--mode",
            "stats",
        ],
        capture_output=True,
        text=True,
    )
    assert ok_proc.returncode == 0

    bad_out = tmp_path / "as_dir"
    bad_out.mkdir()
    err_proc = subprocess.run(
        [sys.executable, str(ROOT_DIR / "main.py"), "-i", str(src_file), "-o", str(bad_out)],
        capture_output=True,
        text=True,
    )
    assert err_proc.returncode == 2