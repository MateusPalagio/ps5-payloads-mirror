import hashlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import catalog
import update_payloads as mirror


class MirrorTests(unittest.TestCase):
    def test_catalogs_and_icons_only_cover_the_two_sources(self):
        entries = mirror.selected()
        self.assertEqual(json.loads(Path("payloads.json").read_text(encoding="utf-8")),
                         [catalog.legacy_entry(p) for p in entries])
        icons = catalog.load_icons()
        self.assertEqual(set(icons), {p["icon_key"] for p in entries})
        sources = {"Fenix46/ShadowMountPlus-14.23", "KacperFR/Kacpers-ViceTuner"}
        self.assertEqual({p["source"] for p in entries},
                         {f"https://github.com/{repo}/releases" for repo in sources})
        readme = Path("README.md").read_text(encoding="utf-8")
        for p in entries:
            key = p["icon_key"]
            self.assertEqual(hashlib.sha256(icons[key].encode()).hexdigest(), key)
            self.assertRegex(p["checksum"], r"^[0-9a-f]{64}$")
            self.assertIn(p["url"], readme)
            self.assertIn(p["url"], (p["source_direct"],
                f"https://github.com/{mirror.REPO}/releases/download/{mirror.TAG}/{p['filename']}"))

    def test_reject_extra_entry(self):
        with patch.object(mirror, "load_catalog", return_value=mirror.selected() + [{"id": "extra"}]):
            with self.assertRaises(ValueError):
                mirror.selected()

    def test_release_selection_is_exact(self):
        for p in mirror.selected():
            asset = {"name": p["source_direct"].split("/")[-1],
                     "browser_download_url": p["source_direct"], "digest": "sha256:" + p["checksum"]}
            release = {"tag_name": p["version"], "published_at": p["last_update"],
                       "assets": [{"name": "extra.elf"}, {"name": "archive.zip"}, asset]}
            self.assertEqual(mirror.metadata(p, release), dict(p, url=p["source_direct"]))
            for bad in [{"name": "other.elf"}, {"digest": None},
                        {"browser_download_url": "https://example.org/file.elf"}]:
                with self.assertRaises(ValueError):
                    mirror.metadata(p, dict(release, assets=[dict(asset, **bad)]))
            with self.assertRaises(ValueError):
                mirror.metadata(p, dict(release, assets=[asset, asset]))

    def test_reject_bad_checksum(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"\x7fELFcorrupt")):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                mirror.download(mirror.selected()[0])

    def test_cleanup_keeps_current_and_unmanaged_files(self):
        entries = mirror.selected()
        old = "ShadowMountPlus_v0.1.elf"
        assets = {n: {"name": n} for n in [old, "other.elf", *(p["filename"] for p in entries)]}
        self.assertEqual(mirror.stale_assets(assets, entries), [{"name": old}])
