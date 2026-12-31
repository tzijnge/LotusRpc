import argparse
import re
import shutil
import subprocess
from pathlib import Path

NEWS_FRAGMENT = re.compile(r"changes/[A-Za-z0-9_-][A-Za-z0-9._-]*\.md")


def git(*args: str) -> None:
    subprocess.run(["git", *args], check=True)  # noqa: S603, S607


def has_staged_changes() -> bool:
    return subprocess.run(["git", "diff", "--staged", "--quiet"], check=False).returncode != 0  # noqa: S607


def used_fragments(path: Path) -> list[str]:
    fragments = path.read_text(encoding="utf-8").splitlines()

    for fragment in fragments:
        if not NEWS_FRAGMENT.fullmatch(fragment):
            message = f"Unexpected path in {path.name}: {fragment!r}"
            raise SystemExit(message)

    return fragments


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--notes", required=True, type=Path)
    parser.add_argument("--token", required=True)
    parser.add_argument("--repository", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    fragments = used_fragments(args.notes / "used-fragments.txt")

    shutil.copyfile(args.notes / "CHANGES.md", "CHANGES.md")
    if fragments:
        git("rm", "--quiet", "--", *fragments)
    git("add", "CHANGES.md")

    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "github-actions[bot]@users.noreply.github.com")
    git("remote", "set-url", "origin", f"https://x-access-token:{args.token}@github.com/{args.repository}")

    if has_staged_changes():
        git("commit", "-m", "Release notes")
    git("fetch", "origin", "main")
    # without this flag, notes that were pushed and reverted before are silently skipped
    git("rebase", "--reapply-cherry-picks", "origin/main")
    git("push", "origin", "HEAD:main")


if __name__ == "__main__":
    main()
