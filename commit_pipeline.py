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
TIMEZONE_OFFSET = "+05:30"


def run_git(args, env=None, check=True, timeout=15):
    """Run a git command with timeout and clear error reporting."""
    try:
        res = subprocess.run(
            ["git"] + args,
            env=env,
            text=True,
            capture_output=True,
            check=False,
            timeout=timeout,
        )
        if check and res.returncode != 0:
            raise RuntimeError(
                f"Git command failed: git {' '.join(args)}\n"
                f"STDOUT: {res.stdout.strip()}\n"
                f"STDERR: {res.stderr.strip()}"
            )
        return res
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"Git command timed out after {timeout}s: git {' '.join(args)}\n"
            "Tip: Close VS Code Source Control tab or delete .git/index.lock and retry."
        )


def ensure_repo_and_remote(repo_root: Path):
    """Initialize git repo, verify git identity, clean stale locks, and set remote."""
    git_dir = repo_root / ".git"
    lock_file = git_dir / "index.lock"
    if lock_file.exists():
        print("Removing stale .git/index.lock...", flush=True)
        lock_file.unlink()

    if not git_dir.exists():
        print("Initializing new Git repository...", flush=True)
        run_git(["init"])
        run_git(["branch", "-M", DEFAULT_BRANCH])
    else:
        current_branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], check=False).stdout.strip()
        if current_branch and current_branch != DEFAULT_BRANCH:
            run_git(["branch", "-M", DEFAULT_BRANCH])

    # Ensure git user.name and user.email exist so git commit never blocks
    name_check = run_git(["config", "user.name"], check=False).stdout.strip()
    email_check = run_git(["config", "user.email"], check=False).stdout.strip()
    if not name_check:
        run_git(["config", "user.name", "Shrikant Kudale"])
    if not email_check:
        run_git(["config", "user.email", "pixelreceives@gmail.com"])

    # Configure origin remote
    remotes = run_git(["remote"], check=False).stdout.splitlines()
    if "origin" in remotes:
        existing_url = run_git(["remote", "get-url", "origin"], check=False).stdout.strip()
        if existing_url != REMOTE_URL:
            print(f"Updating origin -> {REMOTE_URL}", flush=True)
            run_git(["remote", "set-url", "origin", REMOTE_URL])
    else:
        print(f"Adding origin -> {REMOTE_URL}", flush=True)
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
            print("Invalid range: ensure 1 <= minimum <= maximum.\n", flush=True)
        except ValueError:
            print("Please enter valid integers.\n", flush=True)


def find_day_folder(repo_root: Path, day_num: int):
    """Locate Day folder regardless of naming convention (Day-01, Day_01, day-1, etc.)."""
    candidates = [
        f"Day-{day_num:02d}",
        f"Day_{day_num:02d}",
        f"day-{day_num:02d}",
        f"day_{day_num:02d}",
        f"Day-{day_num}",
        f"day-{day_num}",
    ]
    for name in candidates:
        p = repo_root / name
        if p.is_dir():
            return p
    return None


def generate_sorted_timestamps(date_obj: datetime, count: int):
    """Generate `count` ascending timestamps between 09:15:00 and 22:45:00 IST."""
    start_sec = 9 * 3600 + 15 * 60
    end_sec = 22 * 3600 + 45 * 60
    chosen_secs = sorted(random.sample(range(start_sec, end_sec), min(count, end_sec - start_sec)))
    return [
        (date_obj + timedelta(seconds=sec)).strftime(f"%Y-%m-%dT%H:%M:%S{TIMEZONE_OFFSET}")
        for sec in chosen_secs
    ]


def load_day_metadata(day_folder: Path, day_num: int):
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
    run_git(["commit", "-m", message], env=env, check=True)


def main():
    repo_root = Path(__file__).resolve().parent
    os.chdir(repo_root)

    print("=" * 68, flush=True)
    print("  Backdated Git Commit Pipeline — Modern-AI-Engineering-MCP-Agents", flush=True)
    print(f"  Working Dir:   {repo_root}", flush=True)
    print(f"  Target Remote: {REMOTE_URL}", flush=True)
    print("  Schedule:      2026-09-01 to 2026-09-30 (30 Days)", flush=True)
    print("=" * 68, flush=True)

    ensure_repo_and_remote(repo_root)
    min_commits, max_commits = get_commit_bounds()

    print("\nStarting commit generation...\n", flush=True)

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
        day_folder = find_day_folder(repo_root, day_num)

        if day_folder is None:
            print(f"[{date_str}] WARNING: Day {day_num:02d} folder not found in {repo_root}, skipping.", flush=True)
            continue

        num_commits = random.randint(min_commits, max_commits)
        timestamps = generate_sorted_timestamps(current_date, num_commits)
        topic, commit_msgs = load_day_metadata(day_folder, day_num)

        print(f"[{day_folder.name} | {date_str}] Generating {num_commits} commits...", end=" ", flush=True)

        day_files = sorted([p for p in day_folder.rglob("*") if p.is_file()])
        readme_path = day_folder / "README.md"

        chunks = [[] for _ in range(num_commits)]
        for idx, file_path in enumerate(day_files):
            chunks[idx % num_commits].append(file_path)

        commits_made_today = 0

        for c_idx in range(num_commits):
            ts = timestamps[c_idx]
            msg = commit_msgs[c_idx % len(commit_msgs)]
            if c_idx >= len(commit_msgs):
                msg = f"{msg} (iteration {c_idx + 1})"

            if day_num == 1 and c_idx == 0 and root_files:
                run_git(["add", "--"] + root_files, check=False)

            if chunks[c_idx]:
                rel_paths = [str(p.relative_to(repo_root)) for p in chunks[c_idx]]
                run_git(["add", "--"] + rel_paths, check=False)

            if not has_staged_changes():
                target_doc = readme_path if readme_path.exists() else (day_folder / "NOTES.md")
                with open(target_doc, "a", encoding="utf-8") as f:
                    f.write(f"\n<!-- Revision {c_idx + 1} | {date_str} | {msg} -->\n")
                run_git(["add", "--", str(target_doc.relative_to(repo_root))], check=False)

            if has_staged_changes():
                commit_with_date(msg, ts)
                commits_made_today += 1
                total_commits += 1

        print(f"Done ({commits_made_today} commits)", flush=True)
        summary.append((day_folder.name, date_str, commits_made_today, topic[:38]))

    print("\n" + "=" * 68, flush=True)
    print(f"{'Folder':<8} | {'Date':<10} | {'Commits':<7} | {'Topic'}", flush=True)
    print("-" * 68, flush=True)
    for folder, d_str, cnt, top in summary:
        print(f"{folder:<8} | {d_str:<10} | {cnt:<7} | {top}", flush=True)
    print("=" * 68, flush=True)
    print(f"Total Backdated Commits Created: {total_commits}", flush=True)
    print(f"Remote Origin Configured:        {REMOTE_URL}", flush=True)

    if total_commits == 0:
        print("\n[ERROR] 0 commits were created. Make sure commit_pipeline.py is in the same folder as Day-01..Day-30.", flush=True)
        return

    push_now = input("\nPush to GitHub now (git push -u origin main)? [y/N]: ").strip().lower()
    if push_now == "y":
        print("Pushing to origin main (live output below)...\n", flush=True)
        res = subprocess.run(["git", "push", "-u", "origin", DEFAULT_BRANCH])
        if res.returncode == 0:
            print("\nSuccessfully pushed all commits to GitHub!", flush=True)
        else:
            print("\nPush failed. Run manually: git push -u origin main", flush=True)
    else:
        print("\nRun this command when ready to push:", flush=True)
        print("  git push -u origin main", flush=True)


if __name__ == "__main__":
    main()