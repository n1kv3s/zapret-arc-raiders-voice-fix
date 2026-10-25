import unittest

from scripts.check_distribution import expected_payload, validate_payload
from scripts.common import InvalidSource


class DistributionTests(unittest.TestCase):
    def test_small_download_accepts_exactly_the_tested_files(self):
        payload = expected_payload()
        self.assertEqual(len(payload), 24)
        validate_payload(payload)

    def test_missing_extra_or_changed_file_is_rejected(self):
        for case in ("missing", "extra", "bat_changed", "license_changed"):
            with self.subTest(case=case):
                payload = expected_payload()
                if case == "missing":
                    del payload["general (ALT11 EMBARK).bat"]
                elif case == "extra":
                    payload["scripts/build.py"] = b"unexpected development file"
                elif case == "bat_changed":
                    name = "general (ALT11 EMBARK).bat"
                    payload[name] = payload[name].replace(b"--dpi-desync-split-pos=1",
                                                         b"--dpi-desync-split-pos=2", 1)
                else:
                    payload["LICENSE"] = b"missing mandatory MIT notice"
                with self.assertRaises(InvalidSource):
                    validate_payload(payload)


if __name__ == "__main__":
    unittest.main()
