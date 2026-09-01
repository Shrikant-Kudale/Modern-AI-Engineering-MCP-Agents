import os
import json
import random
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

REMOTE_URL = "https://github.com/Shrikant-Kudale/Modern-AI-Engineering-MCP-Agents.git"
DEFAULT_BRANCH = "main"
START_DATE = datetime(2026, 9, 1)
TOTAL_DAYS = 30
TIMEZONE_OFFSET = "+05:30"  # IST


def run_git(args, env=None, check=True):
    """Run a git command cleanly and return CompletedProcess."""
    return subprocess.run(
        ["git"] + args,
        env=env,
        text=True,
        capture_output=True,
        check=check,
    )


def ensure_repo_and_remote(repo_root: Path):
    """Initialize git repo on 'main' and configure origin remote URL."""
    git_dir = repo_root / ".git"
    if not git_dir.exists():
        print("Initializing new Git repository...")
        run_git(["init"])
        run_git(["branch", "-M", DEFAULT_BRANCH])
    else:
        current_branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], check=False).stdout.strip()
        if current_branch and current_branch != DEFAULT_BRANCH:
            run_git(["branch", "-M", DEFAULT_BRANCH])

    # Configure or update remote 'origin'
    remotes = run_git(["remote"], check=False).stdout.splitlines()
    if "origin" in remotes:
        existing_url = run_git(["remote", "get-url", "origin"], check=False).stdout.strip()
        if existing_url != REMOTE_URL:
            print(f"Updating origin remote URL -> {REMOTE_URL}")
            run_git(["remote", "set-url", "origin", REMOTE_URL])
    else:
        print(f"Adding origin remote -> {REMOTE_URL}")
        run_git(["remote", "add", "origin", REMOTE_URL])


def get_commit_bounds():
    """Prompt user for min and max commits per day."""
    while True:
        try:
            min_raw = input("Enter minimum commits per day [default 2]: ").strip()
            max_raw = input("Enter maximum commits per day [default 8]: ").strip()
            min_c = int(min_raw) if min_raw else 2
            max_c = int(max_raw) if max_raw else 8
            if 1 <= min_c <= max_c:
                return min_c, max_c
            print("Invalid range: ensure 1 <= minimum <= maximum.\n")
        except ValueError:
            print("Please enter valid integers.\n")


def generate_sorted_timestamps(date_obj: datetime, count: int):
    """Generate `count` ascending timestamps between 09:15:00 and 22:45:00 IST."""
    start_sec = 9 * 3600 + 15 * 60
    end_sec = 22 * 3600 + 45 * 60
    chosen_secs = sorted(random.sample(range(start_sec, end_sec), min(count, end_sec - start_sec)))
    timestamps = []
    for sec in chosen_secs:
        dt = date_obj + timedelta(seconds=sec)
        timestamps.append(dt.strftime(f"%Y-%m-%dT%H:%M:%S{TIMEZONE_OFFSET}"))
    return timestamps


def load_day_metadata(day_folder: Path, day_num: int, date_str: str):
    """Load commit messages and topic from Day-XX/metadata.json or fallback."""
    meta_file = day_folder / "metadata.json"
    topic = f"Day {day_num:02d} AI Engineering & MCP Module"
    messages = [
        f"feat(day-{day_num:02d}): implement core architecture and module scaffolding",
        f"feat(day-{day_num:02d}): add production pipeline logic and schema validation",
        f"docs(day-{day_num:02d}): document system design, trade-offs, and use cases",
        f"refactor(day-{day_num:02d}): optimize error handling and configuration defaults",
        f"chore(day-{day_num:02d}): update evaluation cases and metadata manifest",
    ]
    if meta_file.exists():
        try:
            data = json.loads(meta_file.read_text(encoding="utf-8"))
            topic = data.get("topic", topic)
            if isinstance(data.get("commit_messages"), list) and data["commit_messages"]:
                messages = data["commit_messages"]
        except Exception:
            pass
    return topic, messages


def has_staged_changes() -> bool:
    """Return True if git index has staged changes ready to commit."""
    res = run_git(["diff", "--cached", "--quiet"], check=False)
    return res.returncode == 1


def commit_with_date(message: str, iso_timestamp: str):
    """Execute a git commit with custom GIT_AUTHOR_DATE and GIT_COMMITTER_DATE."""
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = iso_timestamp
    env["GIT_COMMITTER_DATE"] = iso_timestamp
    run_git(["commit", "-m", message], env=env)


def main():
    repo_root = Path(__file__).resolve().parent
    os.chdir(repo_root)

    print("=" * 68)
    print("  Backdated Git Commit Pipeline — Modern-AI-Engineering-MCP-Agents")
    print(f"  Target Remote: {REMOTE_URL}")
    print("  Schedule:      2026-09-01 to 2026-09-30 (30 Days)")
    print("=" * 68)

    ensure_repo_and_remote(repo_root)
    min_commits, max_commits = get_commit_bounds()

    # Stage root-level files on Day 1 first commit (excluding this script if desired, or including all)
    root_files = [
        p.name for p in repo_root.iterdir()
        if p.is_file() and p.name not in {".DS_Store"}
    ]

    summary = []
    total_commits = 0

    for day_idx in range(TOTAL_DAYS):
        day_num = day_idx + 1
        current_date = START_DATE + timedelta(days=day_idx)
        date_str = current_date.strftime("%Y-%m-%d")
        day_folder = repo_root / f"Day-{day_num:02d}"

        if not day_folder.exists():
            print(f"[WARN] Folder {day_folder.name} not found; skipping {date_str}.")
            continue

        num_commits = random.randint(min_commits, max_commits)
        timestamps = generate_sorted_timestamps(current_date, num_commits)
        topic, commit_msgs = load_day_metadata(day_folder, day_num, date_str)

        # Collect all files inside Day-XX recursively
        day_files = sorted([p for p in day_folder.rglob("*") if p.is_file()])
        readme_path = day_folder / "README.md"

        # Partition files across available commits
        chunks = [[] for _ in range(num_commits)]
        for idx, file_path in enumerate(day_files):
            chunks[idx % num_commits].append(file_path)

        commits_made_today = 0

        for c_idx in range(num_commits):
            ts = timestamps[c_idx]
            msg = commit_msgs[c_idx % len(commit_msgs)]
            if c_idx >= len(commit_msgs):
                msg = f"{msg} (iteration {c_idx + 1})"

            # On Day 1 Commit 1, also stage root repository files
            if day_num == 1 and c_idx == 0 and root_files:
                run_git(["add"] + root_files, check=False)

            # Stage assigned files for this commit slice
            if chunks[c_idx]:
                rel_paths = [str(p.relative_to(repo_root)) for p in chunks[c_idx]]
                run_git(["add"] + rel_paths, check=False)

            # If no new files remain for this commit slice, append a clean progress note to README.md
            if not has_staged_changes():
                target_doc = readme_path if readme_path.exists() else (day_folder / "NOTES.md")
                with open(target_doc, "a", encoding="utf-8") as f:
                    f.write(f"\n<!-- Revision {c_idx + 1} | {date_str} | {msg} -->\n")
                run_git(["add", str(target_doc.relative_to(repo_root))], check=False)

            if has_staged_changes():
                commit_with_date(msg, ts)
                commits_made_today += 1
                total_commits += 1

        summary.append((f"Day-{day_num:02d}", date_str, commits_made_today, topic[:38]))

    # Print summary table
    print("\n" + "=" * 68)
    print(f"{'Folder':<8} | {'Date':<10} | {'Commits':<7} | {'Topic'}")
    print("-" * 68)
    for folder, d_str, cnt, top in summary:
        print(f"{folder:<8} | {d_str:<10} | {cnt:<7} | {top}")
    print("=" * 68)
    print(f"Total Backdated Commits Created: {total_commits}")
    print(f"Remote Origin Configured:        {REMOTE_URL}")

    push_now = input("\nPush to GitHub now (git push -u origin main)? [y/N]: ").strip().lower()
    if push_now == "y":
        print("Pushing to origin main...")
        res = run_git(["push", "-u", "origin", DEFAULT_BRANCH], check=False)
        if res.returncode == 0:
            print("Successfully pushed all commits to GitHub!")
        else:
            print("Push failed. Output:\n", res.stderr)
            print("You can push manually using: git push -u origin main")
    else:
        print("\nRun this command when ready to push:")
        print("  git push -u origin main")


if __name__ == "__main__":
    main()