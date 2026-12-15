#!/usr/bin/env python3
"""Build the release zips that .github/workflows/build-zips.yml publishes.

Writes one <skill>.zip per folder in skills/, plus userflow-all-ai-skills.zip
holding the whole skills/ folder.

A playbook skill names the skills it runs in its frontmatter:

    metadata:
      bundles: "userflow-knowledge-loop userflow-create-reactive-flows"

Its zip also carries each of those skills under <playbook>/bundled/<name>/,
with SKILL.md renamed to instructions.md so loaders don't see a second skill.
That makes the playbook zip work on its own (claude.ai upload, manual
install). The repo itself keeps one copy of every skill.

Usage:
    python3 scripts/build_zips.py <out_dir>
Needs PyYAML.
"""

import re
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
# Keep in sync with BUNDLE_ZIP in validate_repo.py.
BUNDLE_ZIP = "userflow-all-ai-skills"
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}


def files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*")
                  if p.is_file() and p.name not in JUNK and "__MACOSX" not in p.parts)


def bundles(skill: Path) -> list[str]:
    m = re.match(r"^---\n(.*?)\n---\n", (skill / "SKILL.md").read_text(), re.S)
    meta = (yaml.safe_load(m.group(1)) or {}).get("metadata") or {} if m else {}
    value = meta.get("bundles", "") if isinstance(meta, dict) else ""
    return value.split() if isinstance(value, str) else []


def build(out: Path) -> None:
    if (SKILLS / BUNDLE_ZIP).exists():
        sys.exit(f"A skill named {BUNDLE_ZIP} would be overwritten by the {BUNDLE_ZIP}.zip "
                 "bundle. Rename the skill.")
    out.mkdir(parents=True, exist_ok=True)
    skills = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for skill in skills:
        with zipfile.ZipFile(out / f"{skill.name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in files(skill):
                z.write(f, f"{skill.name}/{f.relative_to(skill)}")
            for name in bundles(skill):
                src = SKILLS / name
                if not (src / "SKILL.md").exists():
                    sys.exit(f"skills/{skill.name} bundles {name}, which isn't a skill folder")
                for f in files(src):
                    rel = f.relative_to(src).as_posix()
                    if rel == "SKILL.md":
                        rel = "instructions.md"
                    z.write(f, f"{skill.name}/bundled/{name}/{rel}")
    with zipfile.ZipFile(out / f"{BUNDLE_ZIP}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files(SKILLS):
            z.write(f, f.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/build_zips.py <out_dir>")
    build(Path(sys.argv[1]))
