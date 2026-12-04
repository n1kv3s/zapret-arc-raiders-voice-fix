#!/usr/bin/env python3
"""Build and validate the EMBARK pack for the pinned Flowseal 2.0.0 ZIP."""

import argparse
import io
import subprocess
import zipfile
from pathlib import Path

try:
    from .common import CRLF, EXPECTED_NAMES, ROOT, require, sha256
    from .check_distribution import read_git_payload
except ImportError:
    from common import CRLF, EXPECTED_NAMES, ROOT, require, sha256
    from check_distribution import read_git_payload

SOURCE_SHA256 = "d684dd566ff286a4c4fc5615e06455058859f01e98142e2853468a9509ac3d70"
ALT7_TEST_SHA256 = "924893b05c0e7b563b829e6edbf8fc7adba3de52eec17773fba1d628b6a2ce77"
FILENAME = "zapret-embark-flowseal-2.0.0-v0.2.0.zip"
SOURCE_NAMES = (*EXPECTED_NAMES, "general (ALT14).bat", "general (FAKE TLS AUTO ALT4).bat")
ANCHOR = b'--name="Domain TLS" ^' + CRLF
# The upstream h template excludes epicgames.com. Import only the i template,
# so the dedicated RTC profile retains IP exclusions without that host exclusion.
# Keep the tested internal name so ALT7 builds byte-identically to the trial BAT.
PROFILE = CRLF.join((
    b'--name="Embark RTC TEST" ^',
    b"--filter-tcp=443 ^",
    b"--filter-l7=tls ^",
    b"--hostlist-domains=rtcp.on.epicgames.com ^",
    b"--import=i ^",
    b"--payload=tls_client_hello ^",
    b"--lua-desync=multisplit:pos=1 ^",
    b"--new ^",
    b"",
    b"",
))


def command_lines(data):
    """Read the continued command as the 2.0.0 service parser sees it."""
    lines = [line.lstrip() for line in data.split(CRLF) if line.strip()]
    starts = [i for i, line in enumerate(lines)
              if line.startswith(b"start ") and b'winws2.exe"' in line]
    require(len(starts) == 1, "Expected one winws2 launch")
    command = lines[starts[0]:]
    require(all(line.endswith(b"^") for line in command[:-1])
            and not command[-1].endswith(b"^"), "Invalid command continuation")
    return command


def patch_strategy(stock):
    require(stock.endswith(CRLF) and b"\n" not in stock.replace(CRLF, b"")
            and b"\r" not in stock.replace(CRLF, b""), "Expected CRLF")
    require(stock.count(ANCHOR) == 1 and b"rtcp.on.epicgames.com" not in stock,
            "Missing unique insertion point or existing RTC rule")
    original = command_lines(stock)
    require(b"--wf-tcp-out=80,443," in original[0], "Expected TCP 443 capture")
    position = original.index(ANCHOR.rstrip(CRLF))
    require(original[position - 1] == b"--new ^"
            and original.index(b"--template=i ^") < position
            and original.index(b"%YoutubeWSProfile% ^") < position,
            "Expected insertion after templates and YouTube WS")
    patched = stock.replace(ANCHOR, PROFILE + ANCHOR, 1)
    extra = PROFILE.strip().split(CRLF)
    result = command_lines(patched)
    require(result == original[:position] + extra + original[position:]
            and patched.count(PROFILE) == 1
            and patched.replace(PROFILE, b"", 1) == stock,
            "Only the new RTC profile may change")
    return patched


def build_payload(source):
    raw = source.read_bytes()
    require(sha256(raw) == SOURCE_SHA256, "Expected official Flowseal 2.0.0 ZIP")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        prefix = "zapret-discord-youtube-2.0.0/"
        names = [name[len(prefix):] for name in archive.namelist()
                 if name.startswith(prefix + "general") and name.endswith(".bat")]
        require(sorted(names) == sorted(SOURCE_NAMES), "Unexpected strategies in upstream ZIP")
        service = archive.read(prefix + "service.bat")
        require(b'LOCAL_VERSION=2.0.0' in service
                and b'winws2.exe"=!' in service
                and b'%%YoutubeWSProfile%%=%YoutubeWSProfile%' in service,
                "Unexpected service parser")
        files = {}
        for name in sorted(names):
            output = "general (EMBARK).bat" if name == "general.bat" else name[:-5] + " EMBARK).bat"
            files[output] = patch_strategy(archive.read(prefix + name))
    require(sha256(files["general (ALT7 EMBARK).bat"]) == ALT7_TEST_SHA256,
            "ALT7 differs from the Windows test BAT")
    files["README.md"] = (ROOT / "docs/FLOWSEAL-2.0.0.md").read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return files


def zip_payload(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 4, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    result = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as archive:
        require(archive.testzip() is None
                and {name: archive.read(name) for name in archive.namelist()} == files,
                "Packaged ZIP differs from the verified files")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check-git", type=Path, help="Compare ZIP payload with checkout HEAD")
    args = parser.parse_args()
    try:
        files = build_payload(args.source)
        if args.check_git:
            require(read_git_payload(args.check_git) == files,
                    "GitHub checkout differs from the generated pack")
        if args.output:
            args.output.mkdir(parents=True, exist_ok=True)
            bundle = zip_payload(files)
            require(bundle == zip_payload(files), "ZIP is not reproducible")
            exports = {
                FILENAME: bundle,
                "SHA256SUMS.txt": (sha256(bundle) + "  " + FILENAME + "\n").encode("ascii"),
            }
            for name, raw in exports.items():
                path = args.output / name
                require(not path.exists() or path.read_bytes() == raw,
                        "Refusing to overwrite differing export: " + name)
            for name, raw in exports.items():
                path = args.output / name
                if not path.exists():
                    with path.open("xb") as file:
                        file.write(raw)
            print("ZIP SHA-256: " + sha256(bundle))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        parser.exit(1, "Build refused: %s\n" % error)
    print("PASS: 24 BAT files, original CRLF and arguments, ALT7 byte-identical to the test BAT.")


if __name__ == "__main__":
    main()
