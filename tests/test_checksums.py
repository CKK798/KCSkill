import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.write_checksums import digest


class ChecksumTests(unittest.TestCase):
    def test_digest_matches_sha256(self):
        content = b"KCSkill package integrity"
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "package.zip"
            archive.write_bytes(content)
            self.assertEqual(digest(archive), hashlib.sha256(content).hexdigest())


if __name__ == "__main__":
    unittest.main()
