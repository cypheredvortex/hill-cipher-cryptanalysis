#!/usr/bin/env bash
set -e
find . -maxdepth 1 -type d -name "{*" -exec rm -rf {} +
pytest -v
python experiments/make_figures.py
python main.py --help > /dev/null
echo "Validation complète réussie."
