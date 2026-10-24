"""Apply the recorded non-destructive relocation plan once; refuse collisions."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    evidence = ROOT / 'docs/reorganization'
    plan = json.loads((evidence / 'move_plan.json').read_text())
    for old, (new, _, _) in plan.items():
        src, dst = ROOT / old, ROOT / new
        if not src.exists() or src.is_symlink() or dst.exists() or dst.is_symlink():
            raise RuntimeError(f'Refusing missing source or occupied destination: {old} -> {new}')
    # Preserve old paths as relative compatibility aliases: historical hashes and
    # absolute HPC references continue to resolve without rewriting provenance.
    for old, (new, _, _) in plan.items():
        src, dst = ROOT / old, ROOT / new
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        src.symlink_to(os.path.relpath(dst, src.parent), target_is_directory=dst.is_dir())
    rows = json.loads((evidence / 'inventory.json').read_text())
    (evidence / 'moves.json').write_text(json.dumps([r for r in rows if r['old_path'] != r['new_path']], indent=2) + '\n')

if __name__ == '__main__':
    main()
