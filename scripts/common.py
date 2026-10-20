"""Strict handling of the audited Flowseal 1.10.4 archive; no BAT execution."""

import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRLF = b"\r\n"
DOMAIN = b"rtcp.on.epicgames.com"
RULE = (
    b"--filter-tcp=443 --hostlist-domains=rtcp.on.epicgames.com "
    b"--dpi-desync=multisplit --dpi-desync-split-pos=1 --new ^\r\n"
)
LAUNCH_PREFIX = b'start "zapret: %~n0" /min "%BIN%winws.exe" '
EXPECTED_NAMES = (
    ["general.bat", "general (ALT).bat"]
    + ["general (ALT%d).bat" % i for i in range(2, 14)]
    + ["general (EXP).bat"]
    + ["general (%s).bat" % s for s in (
        "SIMPLE FAKE", "SIMPLE FAKE ALT", "SIMPLE FAKE ALT2",
        "FAKE TLS AUTO", "FAKE TLS AUTO ALT", "FAKE TLS AUTO ALT2",
        "FAKE TLS AUTO ALT3",
    )]
)


class InvalidSource(ValueError):
    """Unrecognized or changed input. Nothing should be guessed."""


def require(condition, message):
    if not condition:
        raise InvalidSource(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_lock():
    lock = json.loads((ROOT / "source-lock.json").read_text(encoding="utf-8"))
    require(set(lock["strategies"]) == set(EXPECTED_NAMES),
            "source-lock.json: expected exactly 22 known strategy names")
    return lock


def output_name(name):
    require(name in EXPECTED_NAMES, "Unknown strategy: " + name)
    if name == "general.bat":
        return "general (EMBARK).bat"
    return name[:-5] + " EMBARK).bat"


def structure(data):
    """Return launch index and lines for the supported one-profile-per-line form."""
    require(data.endswith(CRLF), "Expected final CRLF")
    stripped = data.replace(CRLF, b"")
    require(b"\r" not in stripped and b"\n" not in stripped, "Expected CRLF only")
    require(not data.startswith(b"\xef\xbb\xbf"), "Unexpected BOM")
    # All audited strategies are ASCII (also valid UTF-8); output stays bytes.
    try:
        data.decode("ascii")
    except UnicodeDecodeError as error:
        raise InvalidSource("Unknown source encoding") from error
    lines = data.split(CRLF)[:-1]
    launches = [i for i, line in enumerate(lines) if b"winws.exe" in line.lower()]
    require(len(launches) == 1, "Expected one winws.exe launch")
    index = launches[0]
    launch = lines[index]
    require(launch.startswith(LAUNCH_PREFIX), "Unknown winws.exe launch format")
    require(launch.endswith(b" ^"), "Launch must continue onto the next line")
    wf = launch[len(LAUNCH_PREFIX):-2].split(b" ")
    require(len(wf) == 2 and wf[0].startswith(b"--wf-tcp=")
            and wf[1].startswith(b"--wf-udp="), "Unknown capture filters")
    require(b"443" in wf[0].split(b"=", 1)[1].split(b","),
            "TCP 443 is absent from capture filter")
    profiles = lines[index + 1:]
    require(bool(profiles), "Missing filter profiles")
    for n, line in enumerate(profiles):
        last = n == len(profiles) - 1
        require(line.startswith(b"--filter-"), "Non-profile command after launch")
        # FAKE TLS AUTO uses a literal escaped !; service.bat protects it via
        # EXCL_MARK. Preserve those original bytes, normalize only for inspection.
        inspected = line.replace(b"--dpi-desync-fake-tls=^!",
                                 b"--dpi-desync-fake-tls=EXCL_MARK")
        require(not any(c in inspected for c in (b"&", b"|", b"<", b">", b"!", b"\x00")),
                "Unexpected shell metacharacter")
        if last:
            require(b"^" not in inspected and b"--new" not in line,
                    "Last profile must terminate the command")
        else:
            require(line.endswith(b" --new ^") and inspected.count(b"^") == 1
                    and line.count(b"--new") == 1,
                    "Profile boundary/continuation is malformed")
        require(line.count(b'"') % 2 == 0, "Unbalanced quotes")
        transports = len(re.findall(rb"(?:^| )--filter-(?:tcp|udp)=", line))
        # EXP's first original profile matches QUIC without a transport port.
        require(transports == 1 or
                (transports == 0 and line.startswith(b"--filter-l7=quic ")),
                "Unsupported transport/protocol filter")
        require(b"--dpi-desync=" in line, "Missing desync method")
    return index, lines


def insert_rule(original):
    """Byte insertion only; rejects already-patched/unknown structures."""
    require(DOMAIN not in original.lower(), "Epic RTC rule is already present")
    index, lines = structure(original)
    offset = sum(len(line) + 2 for line in lines[:index + 1])
    return original[:offset] + RULE + original[offset:]


def validate_pair(original, modified):
    """Independent reverse check: deleting exactly one added line recovers source."""
    source_index, source_lines = structure(original)
    index, lines = structure(modified)
    require(index == source_index, "Launch was moved")
    require(modified.lower().count(DOMAIN) == 1, "Epic RTC must appear exactly once")
    require(lines[index + 1] + CRLF == RULE, "Epic RTC must be the first profile")
    recovered = CRLF.join(lines[:index + 1] + lines[index + 2:]) + CRLF
    require(recovered == original, "Original commands/bytes were changed")
    require(lines[index] == source_lines[source_index], "Capture ports were changed")
    require(len(lines) == len(source_lines) + 1, "Unexpected number of added lines")
    return len(lines) - index - 1


def read_source(path, lock=None):
    """Read pinned files without extracting or executing the source distribution."""
    lock = lock or load_lock()
    path = Path(path)
    require(path.stat().st_size == lock["archive"]["size"], "Unexpected ZIP size")
    data = path.read_bytes()
    require(sha256(data) == lock["archive"]["sha256"],
            "Unknown ZIP SHA-256; only the audited official 1.10.4 ZIP is supported")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate ZIP entries")
        prefix = lock["archive"]["root"] + "/"
        strategies = {}
        for member in names:
            basename = member.rsplit("/", 1)[-1]
            if basename.lower().startswith("general") and basename.lower().endswith(".bat"):
                require(member == prefix + basename, "Unexpected strategy directory")
                require(basename in EXPECTED_NAMES, "Unsupported BAT: " + basename)
                strategies[basename] = archive.read(member)
        require(set(strategies) == set(EXPECTED_NAMES), "Missing/extra strategies")
        for name, raw in strategies.items():
            require(sha256(raw) == lock["strategies"][name]["source_sha256"],
                    "Source BAT hash mismatch: " + name)
            structure(raw)
        service = archive.read(prefix + "service.bat")
        require(sha256(service) == lock["service_sha256"], "service.bat hash mismatch")
        require(b'set "LOCAL_VERSION=1.10.4"' in service, "Unknown service version")
        # Guard assumptions used by the static parser model.
        for marker in (
            b"-Filter '*.bat'", b"set \"args_with_value=sni host altorder\"",
            b'for %%i in (!line!) do (', b'set "capture=1"',
            b'set "line=!line:*winws.exe"=!"',
            b'EXCL_MARK',
        ):
            require(marker in service, "Unsupported service parser")
        return strategies, service


def service_args(data, tcp="12", udp="12", root="C:\\Zapret\\"):
    """Static model of 1.10.4's capture/token/merge loop, NOT cmd.exe emulation.

    FOR splits unquoted commas, semicolons and equals signs. The service joins
    these back according to mergeargs and the special sni/host/altorder keys.
    Only audited strategy syntax is supported. No commands are run.
    """
    index, lines = structure(data)
    values = {
        "%BIN%": root + "bin\\", "%LISTS%": root + "lists\\",
        "%GameFilterTCP%": tcp, "%GameFilterUDP%": udp,
    }
    merge = 0
    result = ""
    for n, raw in enumerate(lines[index:]):
        line = raw.decode("ascii").replace("^!", "EXCL_MARK")
        if n == 0:
            line = line.split('winws.exe"', 1)[1]
        for key, value in values.items():
            line = line.replace(key, value)
        require("%" not in line, "Unresolved service variable")
        tokens = re.findall(r'"[^"]*"|[^ \t,;=]+', line)
        temp = ""
        for arg in tokens:
            if arg in ("^", "^^"):
                continue
            if arg.startswith("--") and merge:
                merge = 0
            if arg.startswith('"'):
                value = arg[1:-1]
                if ":" not in value:
                    value = "@" + root + value[1:] if value.startswith("@") else root + value
                arg = '\\"' + value + '\\"'
            if merge == 1:
                temp += "," + arg
            elif merge == 3:
                temp += "=" + arg
                merge = 1
            else:
                temp += " " + arg
            if arg.startswith("--"):
                merge = 2
            elif merge >= 1:
                if merge == 2:
                    merge = 1
                if arg.lower() in ("sni", "host", "altorder"):
                    merge = 3
        if temp:
            result += " " + temp
    return result.replace("EXCL_MARK", "!")


def validate_service_delta(original, modified):
    """Compare full modeled service arguments for common Game Filter modes."""
    fragment = (
        " --filter-tcp 443 --hostlist-domains rtcp.on.epicgames.com"
        " --dpi-desync multisplit --dpi-desync-split-pos 1 --new"
    )
    for tcp, udp in (
        ("12", "12"), ("1024-65535", "1024-65535"),
        ("1024-65535", "12"), ("12", "1024-65535"),
        ("2000-2100", "3000-3100"),
    ):
        for root in ("C:\\Zapret\\", "C:\\Test Folder\\Zapret\\"):
            before = service_args(original, tcp, udp, root)
            after = service_args(modified, tcp, udp, root)
            require(after.count(fragment) == 1, "Service loses/duplicates the new profile")
            require(after.replace(" " + fragment, "", 1) == before,
                    "Service model changed original arguments")
            require(after.index(fragment) < after.index(" --filter-udp"),
                    "Service profile order is incorrect")


def validate_directory(directory, originals=None, lock=None):
    lock = lock or load_lock()
    directory = Path(directory)
    require(directory.is_dir() and not directory.is_symlink(), "Invalid strategy directory")
    paths = {p.name: p for p in directory.iterdir()}
    expected = {output_name(name) for name in EXPECTED_NAMES}
    require(set(paths) == expected, "Expected exactly the 22 EMBARK BAT files")
    report = []
    for name in EXPECTED_NAMES:
        output = output_name(name)
        path = paths[output]
        require(path.is_file() and not path.is_symlink(), "Non-regular strategy file")
        modified = path.read_bytes()
        require(sha256(modified) == lock["strategies"][name]["output_sha256"],
                "Generated BAT hash mismatch: " + output)
        require(modified.count(RULE) == 1, "Missing/duplicate RTC rule: " + output)
        recovered = modified.replace(RULE, b"", 1)
        require(sha256(recovered) == lock["strategies"][name]["source_sha256"],
                "Original BAT hash mismatch after removing RTC rule: " + output)
        original = originals[name] if originals is not None else recovered
        profiles = validate_pair(original, modified)
        validate_service_delta(original, modified)
        if name == "general (ALT11).bat":
            require(sha256(modified) == lock["reference"]["bat_sha256"],
                    "ALT11 differs from the user-tested reference")
        report.append({"source": name, "output": output,
                       "sha256": sha256(modified), "profiles": profiles})
    return report
