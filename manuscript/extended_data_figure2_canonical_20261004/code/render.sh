#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
python3 "$root/code/revise_svg.py"
python3 "$root/code/update_legend.py"
env -u LD_LIBRARY_PATH /usr/bin/python3 "$root/code/export_formats.py"
