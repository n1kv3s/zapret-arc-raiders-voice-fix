#!/usr/bin/env python3
"""Create the small local main commit from a clean development checkout; no push."""

import subprocess

try:
    from .common import ROOT, require
    from .check_distribution import expected_payload, validate_payload, read_git_payload
except ImportError:
    from common import ROOT, require
    from check_distribution import expected_payload, validate_payload, read_git_payload


def git(*args, **kwargs):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], **kwargs)


def main():
    require(git("branch", "--show-current").strip() == b"development",
            "Run from the development branch")
    require(not git("status", "--porcelain").strip(), "Commit development changes first")
    files = expected_payload()
    validate_payload(files)
    previous = git("rev-parse", "refs/heads/main").strip().decode("ascii")
    entries = []
    for name, content in sorted(files.items()):
        blob = git("hash-object", "-w", "--stdin", input=content).strip()
        entries.append(b"100644 blob " + blob + b"\t" + name.encode("utf-8") + b"\0")
    tree = git("mktree", "-z", input=b"".join(entries)).strip().decode("ascii")
    if tree == git("rev-parse", previous + "^{tree}").strip().decode("ascii"):
        print("main already matches the tested distribution.")
        return
    commit = git("commit-tree", tree, "-p", previous, "-m",
                 "Simplify downloads: 22 BAT files, README and MIT license").strip().decode("ascii")
    validate_payload(read_git_payload(ROOT, commit))
    # Compare-and-swap prevents overwriting a concurrent local update.
    git("update-ref", "refs/heads/main", commit, previous)
    print("Prepared local main: " + commit)
    print("No remote repository was changed.")


if __name__ == "__main__":
    main()
