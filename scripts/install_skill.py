"""Install a local copy for Codex without symlinks or administrator privileges."""
import argparse
from pathlib import Path
import shutil
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", type=Path, default=Path.home() / ".agents" / "skills")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("ResearchMentor requires Python 3.11 or newer")
    source = Path(__file__).resolve().parents[1] / "research-mentor"
    target = args.skills_dir.expanduser().resolve() / source.name
    if target.is_relative_to(source) or target.exists() or target.is_symlink():
        parser.error("Choose an unused destination. Refusing to overwrite a skill or copy it into itself.")
    if not (source / "SKILL.md").is_file():
        parser.error("Run this installer from a complete ResearchMentor checkout")
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store",
                                                               ".git", ".research-mentor"))
    print("Installed ResearchMentor. Open a new Codex session in your research project.")


if __name__ == "__main__":
    main()
