import hashlib
import io
import unittest
from unittest.mock import patch

from scripts import update_qbittorrent as updater


class UpdaterTests(unittest.TestCase):
    def test_feed_selects_latest_standard_macos_image(self):
        feed = io.BytesIO(b"""<rss><channel>
          <item><title>/qbittorrent-mac/qbittorrent-5.9.0/qbittorrent-5.9.0.dmg</title></item>
          <item><title>/qbittorrent-mac/qbittorrent-5.10.0/qbittorrent-5.10.0.dmg</title></item>
          <item><title>/qbittorrent-mac/qbittorrent-6.0.0/qbittorrent-6.0.0_lt20.dmg</title></item>
          <item><title>/qbittorrent-mac/qbittorrent-6.0.0/qbittorrent-6.0.0.dmg.asc</title></item>
        </channel></rss>""")
        self.assertEqual(updater.release_version(feed), "5.10.0")

    def test_updates_only_version_and_checksum(self):
        content = '  version "5.2.3"\n  sha256 "' + "a" * 64 + '"\n'
        updated = updater.update_cask(content, "5.3.0", "b" * 64)
        self.assertIn('version "5.3.0"', updated)
        self.assertIn('sha256 "' + "b" * 64 + '"', updated)
        with self.assertRaises(ValueError):
            updater.update_cask(content + content, "5.3.0", "b" * 64)

    def test_checksum_requires_dmg_trailer(self):
        image = b"data" + b"koly" + b"\0" * 508
        with patch.object(updater, "fetch", return_value=io.BytesIO(image)):
            self.assertEqual(updater.download_checksum("5.3.0"), hashlib.sha256(image).hexdigest())
        with patch.object(updater, "fetch", return_value=io.BytesIO(b"<html>error</html>")):
            with self.assertRaises(ValueError):
                updater.download_checksum("5.3.0")


if __name__ == "__main__":
    unittest.main()
