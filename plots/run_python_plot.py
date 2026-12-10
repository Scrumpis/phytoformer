"""Run an existing Python producer with only Pearson-label export styling changed."""
from pathlib import Path
import runpy
import sys
from pearson_labels import install


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('Usage: python plots/run_python_plot.py EXISTING_SCRIPT [unchanged arguments]')
    script = Path(sys.argv[1]).resolve()
    if not script.is_file(): raise SystemExit('Missing producer: ' + str(script))
    install()
    sys.argv = [str(script)] + sys.argv[2:]
    sys.path.insert(0, str(script.parent))
    runpy.run_path(str(script), run_name='__main__')
