import io
import unittest
import zipfile

from scripts.package import release_bytes


class PackageTests(unittest.TestCase):
    def test_reproducible_text_only_release(self):
        first = release_bytes()
        self.assertEqual(first, release_bytes())
        with zipfile.ZipFile(io.BytesIO(first)) as archive:
            names = archive.namelist()
            self.assertEqual(len(names), 27)
            self.assertEqual(len([n for n in names if n.endswith(".bat")]), 22)
            self.assertFalse(any(n.lower().endswith((".exe", ".dll", ".sys", ".ps1"))
                                 for n in names))
            self.assertNotIn("service.bat", names)
            self.assertIsNone(archive.testzip())
            self.assertIn("licenses/Flowseal-LICENSE.txt", names)
            self.assertIn("licenses/zapret-LICENSE.txt", names)


if __name__ == "__main__":
    unittest.main()
