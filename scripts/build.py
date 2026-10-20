#!/usr/bin/env python3
"""Generate copies from the pinned ZIP. Never overwrite a differing directory."""

import argparse
import shutil
import tempfile
from pathlib import Path

try:
    from .common import (ROOT, InvalidSource, insert_rule, load_lock, output_name,
                         read_source, require, sha256, validate_directory)
except ImportError:
    from common import (ROOT, InvalidSource, insert_rule, load_lock, output_name,
                        read_source, require, sha256, validate_directory)


def build(source, output):
    lock = load_lock()
    originals, _ = read_source(source, lock)
    generated = {}
    for name, raw in originals.items():
        modified = insert_rule(raw)
        require(sha256(modified) == lock["strategies"][name]["output_sha256"],
                "Unexpected generated hash: " + name)
        generated[output_name(name)] = modified
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        # A repeated identical build is a no-op; differing/user files are preserved.
        validate_directory(output, originals, lock)
        return "unchanged"
    require(output.parent.is_dir(), "Output parent directory must already exist")
    temporary = Path(tempfile.mkdtemp(prefix=".embark-", dir=output.parent))
    try:
        for name, data in generated.items():
            (temporary / name).write_bytes(data)
        validate_directory(temporary, originals, lock)
        temporary.rename(output)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return "created"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Official Flowseal 1.10.4 ZIP")
    parser.add_argument("--output", type=Path, default=ROOT / "strategies")
    args = parser.parse_args()
    try:
        status = build(args.source, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, "Build refused: %s\n" % error)
    print("22 strategies: %s; source ZIP was not changed." % status)


if __name__ == "__main__":
    main()
