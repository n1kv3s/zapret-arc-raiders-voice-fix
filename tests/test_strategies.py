"""Regression and refusal tests. BAT files and binaries are never executed here."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.build import build
from scripts.common import (
    ROOT, RULE, EXPECTED_NAMES, InvalidSource, insert_rule, load_lock, output_name,
    read_source, service_args, sha256, validate_directory, validate_pair,
    validate_service_delta,
)


class StrategyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path(os.environ.get("ZAPRET_SOURCE_ZIP", ROOT / ".cache/upstream.zip"))
        if not cls.source.is_file():
            raise RuntimeError("Run python scripts/fetch_source.py or set ZAPRET_SOURCE_ZIP")
        cls.lock = load_lock()
        cls.originals, cls.service = read_source(cls.source, cls.lock)
        cls.alt11 = cls.originals["general (ALT11).bat"]

    def test_all_22_copies_preserve_original_bytes(self):
        for name, original in self.originals.items():
            with self.subTest(name=name):
                actual = (ROOT / "strategies" / output_name(name)).read_bytes()
                validate_pair(original, actual)
                self.assertEqual(insert_rule(original), actual)
                self.assertEqual(actual.replace(RULE, b""), original)

    def test_complete_directory_and_reference_hash(self):
        self.assertEqual(len(validate_directory(ROOT / "strategies", self.originals)), 22)

    def test_expected_names_and_no_original_name_collision(self):
        self.assertEqual(len(EXPECTED_NAMES), 22)
        outputs = {output_name(n) for n in EXPECTED_NAMES}
        self.assertEqual(len(outputs), 22)
        self.assertFalse(outputs & set(EXPECTED_NAMES))

    def test_unknown_name_refused(self):
        with self.assertRaises(InvalidSource):
            output_name("general (ALT14).bat")

    def test_repeated_rule_refused(self):
        with self.assertRaises(InvalidSource):
            insert_rule(insert_rule(self.alt11))

    def test_alternate_epic_profile_refused(self):
        raw = self.alt11.replace(b"--filter-udp=443", b"--hostlist-domains=RTCP.ON.EPICGAMES.COM", 1)
        with self.assertRaises(InvalidSource):
            insert_rule(raw)

    def test_unrecognized_launch_refused(self):
        for raw in (
            self.alt11.replace(b'start "zapret: %~n0"', b"call"),
            self.alt11 + self.alt11,
            self.alt11.replace(b'winws.exe"', b'other.exe"'),
        ):
            with self.subTest(raw=sha256(raw)), self.assertRaises(InvalidSource):
                insert_rule(raw)

    def test_lf_mixed_line_endings_bom_and_encoding_refused(self):
        for raw in (
            self.alt11.replace(b"\r\n", b"\n"),
            self.alt11.replace(b"\r\n", b"\n", 1),
            b"\xef\xbb\xbf" + self.alt11,
            self.alt11.replace(b"UTF-8", b"\xff"),
        ):
            with self.subTest(raw=sha256(raw)), self.assertRaises(InvalidSource):
                insert_rule(raw)

    def test_missing_capture_port_refused(self):
        raw = self.alt11.replace(b"--wf-tcp=80,443,", b"--wf-tcp=80,", 1)
        with self.assertRaises(InvalidSource):
            insert_rule(raw)

    def test_hanging_continuation_and_missing_profile_boundary_refused(self):
        for raw in (
            self.alt11.replace(b" --new ^\r\n", b" ^\r\n", 1),
            self.alt11[:-2] + b" ^\r\n",
            self.alt11.replace(b' --wf-udp=', b' ^\r\n--wf-udp=', 1),
        ):
            with self.subTest(raw=sha256(raw)), self.assertRaises(InvalidSource):
                insert_rule(raw)

    def test_appended_command_refused(self):
        with self.assertRaises(InvalidSource):
            insert_rule(self.alt11 + b"echo unexpected-command\r\n")

    def test_inline_shell_command_refused(self):
        raw = self.alt11.replace(b" --new ^", b" & echo unexpected --new ^", 1)
        with self.assertRaises(InvalidSource):
            insert_rule(raw)

    def test_changed_header_and_original_option_detected(self):
        good = insert_rule(self.alt11)
        for modified in (
            good.replace(b"@echo off", b"@echo on"),
            good.replace(b"--dpi-desync-repeats=11", b"--dpi-desync-repeats=12", 1),
            b"echo unexpected-command\r\n" + good,
        ):
            with self.subTest(raw=sha256(modified)), self.assertRaises(InvalidSource):
                validate_pair(self.alt11, modified)

    def test_duplicate_or_moved_rule_detected(self):
        good = insert_rule(self.alt11)
        misplaced = good.replace(RULE, b"")
        boundary = misplaced.index(b"--new ^\r\n") + len(b"--new ^\r\n")
        misplaced = misplaced[:boundary] + RULE + misplaced[boundary:]
        for modified in (good.replace(RULE, RULE + RULE), misplaced):
            with self.subTest(raw=sha256(modified)), self.assertRaises(InvalidSource):
                validate_pair(self.alt11, modified)

    def test_udp_capture_change_detected(self):
        modified = insert_rule(self.alt11).replace(b"--wf-udp=443,", b"--wf-udp=1-65535,", 1)
        with self.assertRaises(InvalidSource):
            validate_pair(self.alt11, modified)

    def test_service_model_all_strategies_and_modes(self):
        for name, raw in self.originals.items():
            with self.subTest(name=name):
                validate_service_delta(raw, insert_rule(raw))

    def test_auto_tls_escaped_exclamation_and_sni_preserved(self):
        original = self.originals["general (FAKE TLS AUTO).bat"]
        modified = insert_rule(original)
        self.assertEqual(original.count(b"^!"), modified.count(b"^!"))
        modeled = service_args(modified)
        self.assertIn("--dpi-desync-fake-tls !", modeled)
        self.assertIn("rnd,dupsid,sni=www.google.com", modeled)
        self.assertNotIn("EXCL_MARK", modeled)

    def test_exp_quic_profile_and_alt5_warning_preserved(self):
        exp = self.originals["general (EXP).bat"]
        self.assertIn(b"--filter-l7=quic ", exp)
        validate_pair(exp, insert_rule(exp))
        self.assertIn(b":: NOT RECOMMENDED\r\n",
                      insert_rule(self.originals["general (ALT5).bat"]))

    def test_build_twice_is_identical_and_preserves_source(self):
        before = sha256(self.source.read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "generated"
            self.assertEqual(build(self.source, output), "created")
            mtimes = {p.name: p.stat().st_mtime_ns for p in output.iterdir()}
            self.assertEqual(build(self.source, output), "unchanged")
            self.assertEqual(mtimes, {p.name: p.stat().st_mtime_ns for p in output.iterdir()})
            for path in output.iterdir():
                self.assertEqual(path.read_bytes(), (ROOT / "strategies" / path.name).read_bytes())
        self.assertEqual(before, sha256(self.source.read_bytes()))

    def test_build_refuses_conflicting_directory_without_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "generated"
            output.mkdir()
            keep = output / "keep.txt"
            keep.write_bytes(b"Do not overwrite")
            with self.assertRaises(InvalidSource):
                build(self.source, output)
            self.assertEqual([p.name for p in output.iterdir()], ["keep.txt"])
            self.assertEqual(keep.read_bytes(), b"Do not overwrite")

    def test_unknown_archive_refused_before_output_is_created(self):
        with tempfile.TemporaryDirectory() as temp:
            bad = Path(temp) / "changed.zip"
            data = bytearray(self.source.read_bytes())
            data[-1] ^= 1
            bad.write_bytes(data)
            output = Path(temp) / "generated"
            with self.assertRaises(InvalidSource):
                build(bad, output)
            self.assertFalse(output.exists())

    def test_missing_extra_and_tampered_strategy_detected(self):
        for case in ("missing", "extra", "tampered"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                output = Path(temp) / "strategies"
                shutil.copytree(ROOT / "strategies", output)
                victim = output / "general (ALT11 EMBARK).bat"
                if case == "missing":
                    victim.unlink()
                elif case == "extra":
                    (output / "unwanted.exe").write_bytes(b"not an executable")
                else:
                    victim.write_bytes(victim.read_bytes() + b"echo unexpected\r\n")
                with self.assertRaises(InvalidSource):
                    validate_directory(output)


if __name__ == "__main__":
    unittest.main()
