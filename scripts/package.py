#!/usr/bin/env python3
"""Build a reproducible BAT-only release ZIP from an explicit file allowlist."""

import argparse
import io
import zipfile
from pathlib import Path

try:
    from .common import ROOT, EXPECTED_NAMES, output_name, require, sha256, validate_directory
except ImportError:
    from common import ROOT, EXPECTED_NAMES, output_name, require, sha256, validate_directory

VERSION = "v0.1.0"
FILENAME = "zapret-arc-raiders-voice-fix-%s.zip" % VERSION


def release_bytes():
    validate_directory(ROOT / "strategies")
    files = {output_name(name): ROOT / "strategies" / output_name(name)
             for name in EXPECTED_NAMES}
    files.update({
        "README.txt": ROOT / "docs/RELEASE_README.txt",
        "LICENSE": ROOT / "LICENSE",
        "THIRD_PARTY_NOTICES.md": ROOT / "THIRD_PARTY_NOTICES.md",
        "licenses/Flowseal-LICENSE.txt": ROOT / "licenses/Flowseal-LICENSE.txt",
        "licenses/zapret-LICENSE.txt": ROOT / "licenses/zapret-LICENSE.txt",
    })
    buffer = io.BytesIO()
    # ZIP_STORED avoids zlib-version-dependent output; this text-only ZIP is small.
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, source in sorted(files.items()):
            require(source.is_file() and not source.is_symlink(), "Invalid release input")
            info = zipfile.ZipInfo(name, date_time=(2026, 10, 20, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes())
    data = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.testzip() is None, "Release ZIP CRC failure")
        require(set(archive.namelist()) == set(files), "Unexpected release member")
        for name, source in files.items():
            require(archive.read(name) == source.read_bytes(), "Release member differs: " + name)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        data = release_bytes()
        require(data == release_bytes(), "Release was not reproducible")
        checksum = ("%s  %s\n" % (sha256(data), FILENAME)).encode("ascii")
        artifacts = {FILENAME: data, "SHA256SUMS.txt": checksum}
        args.output.mkdir(parents=True, exist_ok=True)
        # Preflight both files before writing either one.
        for name, content in artifacts.items():
            path = args.output / name
            require(not path.is_symlink(), "Refusing symlink output")
            if path.exists():
                require(path.is_file() and path.read_bytes() == content,
                        "Refusing to overwrite a differing artifact: " + str(path))
        for name, content in artifacts.items():
            path = args.output / name
            if not path.exists():
                with path.open("xb") as file:
                    file.write(content)
    except (OSError, ValueError) as error:
        parser.exit(1, "Packaging failed: %s\n" % error)
    print(str(args.output / FILENAME))
    print("SHA-256: " + sha256(data))


if __name__ == "__main__":
    main()
