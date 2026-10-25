#!/usr/bin/env python3
"""Check the small main branch without executing or relying on checkout filters."""

import argparse
import subprocess
import tempfile
from pathlib import Path

try:
    from .common import ROOT, EXPECTED_NAMES, output_name, require, validate_directory
except ImportError:
    from common import ROOT, EXPECTED_NAMES, output_name, require, validate_directory


def expected_payload():
    files = {output_name(name): (ROOT / "strategies" / output_name(name)).read_bytes()
             for name in EXPECTED_NAMES}
    files.update({name: (ROOT / name).read_bytes() for name in ("README.md", "LICENSE")})
    return files


def validate_payload(files):
    expected = expected_payload()
    require(set(files) == set(expected), "main must contain only 22 BAT files, README.md and LICENSE")
    for name, content in files.items():
        require(content == expected[name], "main differs from the tested development source: " + name)
    with tempfile.TemporaryDirectory(prefix="embark-main-check-") as temp:
        folder = Path(temp)
        for name, content in files.items():
            if name.endswith(".bat"):
                (folder / name).write_bytes(content)
        validate_directory(folder)


def read_git_payload(repository, ref="HEAD"):
    # git cat-file reads original blob bytes, unaffected by core.autocrlf.
    raw = subprocess.check_output(
        ["git", "-C", str(repository), "ls-tree", "-z", ref])
    files = {}
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        header, name = entry.split(b"\t", 1)
        mode, kind, object_id = header.split()
        require(mode == b"100644" and kind == b"blob", "Directories/symlinks are not allowed in main")
        filename = name.decode("utf-8")
        files[filename] = subprocess.check_output(
            ["git", "-C", str(repository), "cat-file", "blob", object_id.decode("ascii")])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    try:
        validate_payload(read_git_payload(args.repository, args.ref))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, "Distribution check failed: %s\n" % error)
    print("PASS: main contains exactly 22 verified BAT files, README.md and LICENSE.")


if __name__ == "__main__":
    main()
