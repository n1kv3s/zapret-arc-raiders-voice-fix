#!/usr/bin/env python3
"""Download only the locked upstream ZIP for validation. Never run its contents."""

import argparse
import tempfile
import urllib.request
from pathlib import Path

try:
    from .common import ROOT, load_lock, read_source, require, sha256
except ImportError:
    from common import ROOT, load_lock, read_source, require, sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache" / "upstream.zip")
    args = parser.parse_args()
    lock = load_lock()
    try:
        if args.output.exists():
            read_source(args.output, lock)
            print("Pinned source ZIP already verified.")
            return
        request = urllib.request.Request(lock["archive"]["url"],
                                         headers={"User-Agent": "zapret-arc-raiders-validation"})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read(lock["archive"]["size"] + 1)
        require(len(data) == lock["archive"]["size"], "Unexpected download size")
        require(sha256(data) == lock["archive"]["sha256"], "Download SHA-256 mismatch")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(data)
        try:
            read_source(temporary, lock)
            # Exclusive creation preserves an existing file even if one appears now.
            with args.output.open("xb") as destination:
                destination.write(data)
        finally:
            temporary.unlink()
    except (OSError, ValueError) as error:
        parser.exit(1, "Download failed: %s\n" % error)
    print("Downloaded and verified the pinned official ZIP. Nothing was executed.")


if __name__ == "__main__":
    main()
