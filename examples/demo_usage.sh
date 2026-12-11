#!/usr/bin/env bash
python main.py --help
python main.py -i data/input.json -o data/output.json --mode process --genre Rock --max-seconds 240 -v
python main.py -i data/input.json --mode analyze --bpm-range 100 130 -v
python main.py -i data/input.json --mode stats