#!/usr/bin/env bash
set -euo pipefail

source .venv/bin/activate
python3 main.py ../../tmp/docs ./summaries --model gemini-3-flash-preview
