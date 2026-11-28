import tempfile
import unittest
from pathlib import Path

from fivem_devtoolkit.scanner import scan_folder


class ScannerTests(unittest.TestCase):
    def test_detects_missing_declared_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            resource = root / "my_resource"
            resource.mkdir()
            (resource / "fxmanifest.lua").write_text(
                "fx_version 'cerulean'\ngame 'gta5'\nclient_script 'client.lua'\n",
                encoding="utf-8",
            )
            report = scan_folder(root)
            codes = [
                finding["code"]
                for result in report["results"]
                for finding in result["findings"]
            ]
            self.assertIn("DECLARED_FILE_MISSING", codes)

    def test_detects_missing_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            resource = root / "empty_resource"
            resource.mkdir()
            report = scan_folder(root)
            self.assertEqual(report["resources_scanned"], 0)


if __name__ == "__main__":
    unittest.main()
