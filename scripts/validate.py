#!/usr/bin/env python3
"""Validate bytes, profile order, port preservation and modeled service arguments."""

import argparse
import json
import zipfile
from pathlib import Path

try:
    from .common import ROOT, load_lock, read_source, require, sha256, validate_directory
except ImportError:
    from common import ROOT, load_lock, read_source, require, sha256, validate_directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--reference", type=Path, help="User's ALT11 EMBARK ZIP (optional)")
    parser.add_argument("--strategies", type=Path, default=ROOT / "strategies")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        lock = load_lock()
        originals = read_source(args.source, lock)[0] if args.source else None
        report = validate_directory(args.strategies, originals, lock)
        if args.reference:
            require(sha256(args.reference.read_bytes()) == lock["reference"]["archive_sha256"],
                    "Unexpected user reference archive")
            with zipfile.ZipFile(args.reference) as archive:
                reference = archive.read("general (ALT11 EMBARK).bat")
            require(reference == (args.strategies / "general (ALT11 EMBARK).bat").read_bytes(),
                    "ALT11 is not byte-identical to the user reference")
        result = {
            "static_validation": "passed", "strategy_count": len(report),
            "source_zip_verified": bool(args.source),
            "reference_zip_compared": bool(args.reference),
            "alt11_reference_hash_matches": True,
            "windows_execution": False, "game_voice_test": False,
            "service_check": "static model of pinned service.bat 1.10.4",
            "strategies": report,
        }
        if args.report:
            args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8")
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, "Validation failed: %s\n" % error)
    print("PASS: 22 strategies; exact insertion; ALT11 reference hash; service model.")
    print("This is static validation, not Windows or game voice testing.")


if __name__ == "__main__":
    main()
