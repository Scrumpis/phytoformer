# Agent guide

Read root `AGENTS.md`, current publication status and the repository map. Choose a named claim
and trace its manifest entry before editing. Repository skills are at `skills/*/SKILL.md`:
usage, development, manuscript reproduction, auditing and scientific challenge.

The preferred `.agents/skills/` destination is **blocked by this session's explicitly read-only
`.agents/` permission rule**. No bypass or permission change was attempted. Skills are supplied in
`skills/` for manual loading; an authorized maintainer can later copy them into `.agents/skills/`.
Claude Code and other agents can read these same files directly and use `AGENTS.md` as project
guidance; automatic skill discovery is not claimed. No provider-specific config was overwritten.

For development, use the existing scientific environment and execute relevant tests. Training scripts
parse CLI arguments at import time: inspect or use the established test import helpers rather than
importing them casually. CLI `--help` is not guaranteed to avoid heavyweight imports.
Run `python tools/validate_repository_structure.py` to verify relocations and compatibility aliases.
Use the report's command log for tested scope. Reproduction and independent validation are distinct:
matching an archived table cannot alone establish correct target geometry or absence of leakage.

Deliver a concise account of changes, scientific implications, executed commands, failures, inaccessible
dependencies and next actions. Append substantive work to `PUBLICATION_STATUS.md`.

## Verified discovery limitation

The directory has UNIX mode0555 and the session explicitly grants `.agents/` read-only access.
The available writable roots are this repository (excluding protected paths) and `/tmp`; no authorized
user-scoped discovery location is writable here. No chmod, protected-directory write, or installation
over an existing skill was attempted. Codex supports repository `.agents/skills`, user
`$HOME/.agents/skills`, and symlinked skill folders according to the
[official local skill documentation](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).
Those are documentation-supported locations, not verified automatic discovery in this session.
Use the five explicit file paths in root AGENTS.md. All five frontmatters and referenced operations
were validated; see docs/FINAL_INTEGRATION_AUDIT.md.

Test-tool versions are declared in `reproducibility/requirements-audit.txt`. The executed audit used
the existing scientific environment plus inherited HPC pytest; a clean environment build is not certified.
Inspect recorded runtime versions and use an isolated environment for future dependency resolution.

## Installation from a fresh clone

Manual loading works immediately from a clone: read the five `skills/*/SKILL.md` paths listed in
AGENTS.md while working at the repository root. No generated or external data are needed to read them.
For an ordinary writable clone, an authorized maintainer can install without overwriting an existing
skill by copying each directory into `.agents/skills/<name>`. For example, from repository root:

```bash
python - <<'PY'
from pathlib import Path
import shutil
destination = Path('.agents/skills')
sources = sorted(Path('skills').glob('phytoformer-*'))
assert len(sources) == 5
assert all(not (destination / p.name).exists() and not (destination / p.name).is_symlink()
           for p in sources), 'Refusing to overwrite installed skills'
destination.mkdir(parents=True, exist_ok=True)
for source in sources:
    shutil.copytree(source, destination / source.name)
PY
```

The same copy procedure is validated into a temporary installation directory during integration;
the protected `.agents/` directory in this worktree is unchanged. Actual client discovery/activation
must be checked in the receiving client, using its skill selector. File/frontmatter checks do not
prove discovery. Supported locations and symlinks were rechecked against the
[official local-skill documentation](https://learn.chatgpt.com/docs/build-skills) on October 24.
