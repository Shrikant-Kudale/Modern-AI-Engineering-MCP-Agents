"""Commit the sprint day by day, with real timestamps. Standard library only.

Each day's metadata.json lists logical commit groups. Commit one day at a time
as you work through it, or commit everything that is still pending.
Git assigns the actual date and time; curriculum dates are never used as commit dates.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROOT_FILES = ["README.md", "repo_metadata.json", "requirements.txt", ".gitignore", "commit_pipeline.py"]


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE")}
    done = subprocess.run(["git", *args], cwd=ROOT, env=env, capture_output=True, text=True)
    if check and done.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{done.stderr.strip()}")
    return done


def prepare_repository() -> None:
    if not (ROOT / ".git").exists():
        git("init")
        git("symbolic-ref", "HEAD", "refs/heads/main")
    elif git("rev-parse", "--verify", "HEAD", check=False).returncode != 0:
        git("symbolic-ref", "HEAD", "refs/heads/main")
    elif git("branch", "--show-current").stdout.strip() != "main":
        raise SystemExit("This repository has history on another branch. Switch to 'main' and run again.")
    for key in ("user.name", "user.email"):
        if not git("config", key, check=False).stdout.strip():
            raise SystemExit(f'Set your identity first: git config --global {key} "..."')


def pending(paths: list[str]) -> bool:
    return bool(git("status", "--porcelain", "--", *paths).stdout.strip())


def commit(message: str, files: list[str]) -> int:
    present = [f for f in files if (ROOT / f).is_file()]
    if not present:
        return 0
    tracked = bool(git("ls-files", "--", *present).stdout.strip())
    git("add", "--", *present)
    if git("diff", "--cached", "--quiet", "--", *present, check=False).returncode == 0:
        return 0
    if tracked:
        message = f"chore: update {', '.join(present)}"
    git("commit", "-m", message, "--", *present)
    return 1


def commit_day(folder: Path) -> int:
    meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    total = 0
    for group in meta["commit_groups"]:
        total += commit(group["message"], [f"{folder.name}/{name}" for name in group["files"]])
    return total


def choose(days: list[Path]) -> list[Path]:
    open_days = [d for d in days if pending([d.name])]
    if not open_days:
        return []
    print(f"{len(open_days)} day(s) have uncommitted files. Next: {open_days[0].name}")
    answer = input("Commit [n]ext day, [a]ll pending days, or enter a day number: ").strip().lower()
    if answer in ("", "n"):
        return open_days[:1]
    if answer == "a":
        return open_days
    if answer.isdigit():
        match = [d for d in open_days if d.name == f"Day-{int(answer):02d}"]
        if match:
            return match
    raise SystemExit("Nothing selected: that is not a pending day or a valid option.")


def main() -> int:
    prepare_repository()
    rows: list[tuple[str, int]] = []
    root_count = commit("chore: add repository overview and tooling", ROOT_FILES)
    if root_count:
        rows.append(("root", root_count))
    days = sorted(p for p in ROOT.glob("Day-*") if (p / "metadata.json").is_file())
    for folder in choose(days):
        rows.append((folder.name, commit_day(folder)))
    if not rows:
        print("Nothing to commit.")
        return 0
    print(f"\n{'Folder':<10}{'Commits':>8}")
    print("-" * 18)
    for name, count in rows:
        print(f"{name:<10}{count:>8}")
    print("-" * 18)
    print(f"{'Total':<10}{sum(c for _, c in rows):>8}\n")
    if not git("remote").stdout.strip():
        print("Next: git remote add origin <your-repository-url>")
    print("Then: git push -u origin main")
    return 0


if __name__ == "__main__":
    sys.exit(main())
