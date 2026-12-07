"""Open a pull request with the files apifix changed.

Usage: python -m apifix.pr_bot owner/repo path/to/local/clone
Needs env var GITHUB_TOKEN with write access to the target repo.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

from github import Github


def changed_files(local_dir):
    out = subprocess.run(
        ["git", "-C", local_dir, "diff", "--name-only"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [line for line in out.splitlines() if line.strip()]


def build_body(files):
    lines = [
        "Automated migration by **apifix** (Welvox).",
        "",
        "Deprecated SDK calls were found and updated. Files changed:",
        "",
    ]
    lines += [f"- `{f}`" for f in files]
    lines += ["", "Please review the diff and run your tests before merging."]
    return "\n".join(lines)


def open_pr(repo_name, local_dir, token, base=None):
    files = changed_files(local_dir)
    if not files:
        print("No changes to commit.")
        return None

    repo = Github(token).get_repo(repo_name)
    base = base or repo.default_branch
    branch = f"apifix/{int(time.time())}"
    repo.create_git_ref(
        f"refs/heads/{branch}", repo.get_branch(base).commit.sha
    )

    for path in files:
        content = (Path(local_dir) / path).read_text()
        current = repo.get_contents(path, ref=branch)
        repo.update_file(
            path,
            f"apifix: migrate deprecated calls in {path}",
            content,
            current.sha,
            branch=branch,
        )

    pr = repo.create_pull(
        title="apifix: migrate deprecated SDK calls",
        body=build_body(files),
        head=branch,
        base=base,
    )
    print("Opened PR:", pr.html_url)
    return pr.html_url


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python -m apifix.pr_bot owner/repo path/to/local/clone")
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    open_pr(sys.argv[1], sys.argv[2], token)


if __name__ == "__main__":
    main()
