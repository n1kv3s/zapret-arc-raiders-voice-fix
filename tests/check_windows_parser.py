"""Run only the pinned argument parser in cmd.exe, never service installation.

No original BAT, winws.exe, driver, network utility or service command is run.
The exact parser block is copied from the already hash-verified service.bat.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, RULE, insert_rule, read_source, require


def main():
    require(os.name == "nt", "This check requires Windows cmd.exe")
    source = Path(os.environ.get("ZAPRET_SOURCE_ZIP", ROOT / ".cache/upstream.zip"))
    originals, service = read_source(source)
    start = service.index(b":: Args that should be followed by value\r\n")
    end = service.index(b":: Creating service with parsed args\r\n", start)
    parser_block = service[start:end]
    harness = (
        b'@echo off\r\nsetlocal EnableDelayedExpansion\r\n'
        b'set "selectedFile=%CHECK_INPUT%"\r\n'
        + parser_block
        + b'set ARGS=%args%\r\n'
        + b'call set "ARGS=%%ARGS:EXCL_MARK=^!%%"\r\n'
        + b'echo VERIFIED_ARGS:!ARGS!\r\nexit /b 0\r\n'
    )
    fragment = (
        "  --filter-tcp 443 --hostlist-domains rtcp.on.epicgames.com"
        " --dpi-desync multisplit --dpi-desync-split-pos 1 --new"
    )
    comparisons = 0
    with tempfile.TemporaryDirectory(prefix="embark-parser-") as temp:
        folder = Path(temp) / "with spaces"
        folder.mkdir()
        (folder / "parser-only.bat").write_bytes(harness)

        def parse(raw, tcp, udp):
            (folder / "input.txt").write_bytes(raw)
            env = dict(os.environ, CHECK_INPUT="input.txt", GameFilterTCP=tcp, GameFilterUDP=udp)
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", "parser-only.bat"], cwd=folder, env=env,
                capture_output=True, timeout=45,
            )
            require(result.returncode == 0, "cmd.exe parser failed")
            require(not result.stderr.strip(), "Parser stderr: " + result.stderr.decode(errors="replace"))
            lines = result.stdout.decode("ascii").splitlines()
            matches = [line[len("VERIFIED_ARGS:"):] for line in lines
                       if line.startswith("VERIFIED_ARGS:")]
            require(len(matches) == 1, "Parser did not produce exactly one argument line")
            return matches[0]

        for name, original in originals.items():
            for tcp, udp in (("12", "12"), ("1024-65535", "1024-65535")):
                before = parse(original, tcp, udp)
                after = parse(insert_rule(original), tcp, udp)
                require(after.count(fragment) == 1, "RTC rule parsing failed: " + name)
                require(after.replace(fragment, "", 1) == before,
                        "Original service arguments changed: " + name)
                if name == "general (FAKE TLS AUTO).bat":
                    require("--dpi-desync-fake-tls !" in after, "Escaped ! was lost")
                    require("sni=www.google.com" in after, "SNI parameter was lost")
                comparisons += 1
    print("PASS: %d real cmd.exe parser comparisons; no services or drivers were run." % comparisons)


if __name__ == "__main__":
    main()
