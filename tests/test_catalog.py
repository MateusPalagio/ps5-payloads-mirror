import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import catalog
from add_payload import add_payload, document_project
import update_payloads as mirror

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.previous = Path.cwd()
        self.temporary = tempfile.TemporaryDirectory()
        os.chdir(self.temporary.name)
    def tearDown(self):
        os.chdir(self.previous)
        self.temporary.cleanup()
    def test_shared_images_publish_separately_and_survive_catalog_updates(self):
        image = 'data:image/png;base64,aGVsbG8='
        first, second = {'name':'One'}, {'name':'Two'}
        catalog.assign_icon(first, image)
        self.assertTrue(Path('icons.json').exists())
        self.assertFalse(Path('payloads.json').exists())
        catalog.assign_icon(second, image)
        self.assertEqual(first['icon_key'], second['icon_key'])
        self.assertEqual(len(catalog.load_icons()), 1)
        first['version'] = '2.0'
        catalog.save_catalog([first, second])
        saved = json.loads(Path('payloads.json').read_text())
        self.assertIsInstance(saved, list)
        self.assertEqual(saved[0]['version'], '2.0')
        self.assertTrue(all('icon' not in entry for entry in saved))
        v2 = json.loads(Path('payloads_v2.json').read_text())
        self.assertEqual(v2['name'], 'PS5 Payloads')
        self.assertEqual(v2['icons_url'], 'icons.json')
        self.assertEqual(v2['payloads'][0]['version'], '2.0')
        self.assertTrue(all('icon' not in entry for entry in v2['payloads']))
        self.assertEqual(catalog.payload_icon(first), image)
        first.pop('icon_key'); catalog.save_catalog([first,second])
        self.assertIsNone(catalog.payload_icon(first))
        self.assertEqual(catalog.payload_icon(second), image)
        self.assertEqual(catalog.load_catalog(), [first, second])
    def test_invalid_images_do_not_change_files_or_entries(self):
        for image in ['https://bad.invalid/image.png', 'data:image/png;base64,', 'data:image/png;base64,!bad', 'data:image/png;base64,'+'A'*13000]:
            entry={'name':'One'}
            with self.assertRaises(ValueError):catalog.assign_icon(entry,image)
            self.assertEqual(entry, {'name':'One'})
            self.assertFalse(Path('icons.json').exists())
    def test_load_catalog_handles_wrapped_and_bare_formats(self):
        Path('payloads.json').write_text(json.dumps([{'name': 'One'}]))
        self.assertEqual(catalog.load_catalog(), [{'name': 'One'}])
        Path('payloads.json').unlink()
        Path('payloads_v2.json').write_text(json.dumps({'payloads': [{'name': 'Two'}]}))
        self.assertEqual(catalog.load_catalog(), [{'name': 'Two'}])
    def test_load_catalog_prefers_v2_which_carries_ids(self):
        catalog.save_catalog([{'name': 'One'}])
        self.assertEqual(catalog.load_catalog(), [{'name': 'One', 'id': 'one'}])
    def test_payload_id_matches_payload_manager_slot_slug(self):
        # Expected values come from Payload Manager's slot_slug() in src/slot.c.
        cases = {
            'ps5-disk-space-analyzer': 'ps5-disk-space-analyzer', 'PrefBar': 'prefbar',
            'ps5debug-NG': 'ps5debug-ng', 'Disk Space Analyzer': 'disk-space-analyzer',
            'a..b': 'a.-b', 'a._b': 'a.-b', 'a-.b': 'a-.b', '_a': 'a', '-x-': 'x',
            'v1.0': 'v1.0', 'ąb': 'b', '': 'payload', '...': 'payload', 'a' * 300: 'a' * 127,
        }
        for name, expected in cases.items():
            self.assertEqual(catalog.payload_id(name), expected, name)
    def test_ids_are_derived_in_v2_only_and_survive_renames(self):
        entries = [{'name': 'PrefBar'}, {'name': 'other', 'id': 'custom-id'}]
        catalog.save_catalog(entries)
        v1 = json.loads(Path('payloads.json').read_text())
        v2 = json.loads(Path('payloads_v2.json').read_text())['payloads']
        self.assertTrue(all('id' not in entry for entry in v1))
        self.assertEqual([e['id'] for e in v2], ['prefbar', 'custom-id'])
        loaded = catalog.load_catalog()
        loaded[0]['name'] = 'PrefBar Renamed'
        catalog.save_catalog(loaded)
        self.assertEqual(catalog.load_catalog()[0]['id'], 'prefbar')
    def test_file_names_do_not_follow_renames(self):
        entry = {'id': 'ps5-disk-space-analyzer', 'name': 'ps5-disk-space-analyzer',
                 'filename': 'ps5-disk-space-analyzer_v1.0.1.elf', 'version': 'v1.0.1'}
        self.assertEqual(catalog.filename_stem(entry), 'ps5-disk-space-analyzer')
        entry['name'] = 'Disk Space Analyzer'
        self.assertEqual(catalog.filename_stem(entry), 'ps5-disk-space-analyzer')
        # Existing mixed-case stems stay as they are.
        self.assertEqual(catalog.filename_stem({'id': 'prefbar', 'name': 'PrefBar',
                         'filename': 'PrefBar_v1.2.elf', 'version': 'v1.2'}), 'PrefBar')
        # Unrecognisable or missing file names fall back to the id.
        self.assertEqual(catalog.filename_stem({'id': 'demo', 'name': 'Demo App',
                         'filename': 'odd.elf', 'version': 'v1'}), 'demo')
        self.assertEqual(catalog.filename_stem({'name': 'Demo App'}), 'demo-app')
    def test_legacy_catalog_never_gets_names_with_spaces(self):
        catalog.save_catalog([{'name': 'Demo App', 'filename': 'demo_v1.elf', 'version': 'v1'}])
        self.assertEqual(json.loads(Path('payloads.json').read_text())[0]['name'], 'demo')
    def test_invalid_or_duplicate_ids_are_rejected_before_writing(self):
        for entries in ([{'name': 'A', 'id': 'Not Normalized'}],
                        [{'name': 'PrefBar'}, {'name': 'prefbar'}],
                        [{'name': 'x', 'id': 'same'}, {'name': 'y', 'id': 'same'}]):
            with self.assertRaises(ValueError):
                catalog.save_catalog(entries)
            self.assertFalse(Path('payloads_v2.json').exists())


class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.entries = mirror.selected()
        self.path = Path("README.md")
        self.before = self.path.read_text(encoding="utf-8")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.path.write_text(self.before, encoding="utf-8")

    def test_form_updates_a_single_row_and_survives_refresh(self):
        document_project("Example | A", "1.0", "Título", "Ana")
        document_project("EXAMPLE | A", "2.0", "Linha\núnica", "Ana & João")
        document_project("Example B", "1", "<test>", "@author")
        result = self.path.read_text(encoding="utf-8")
        self.assertEqual(result.count("| EXAMPLE &#124; A | 2.0 | Linha única | Ana &#38; João |"), 1)
        self.assertNotIn("| Example &#124; A | 1.0 |", result)
        self.assertIn("| Example B | 1 | &#60;test&#62; | &#64;author |", result)
        self.assertEqual(result.split("<!-- PROJECTS_START -->")[0],
                         self.before.split("<!-- PROJECTS_START -->")[0])
        mirror.update_readme(self.entries)
        self.assertEqual(self.path.read_text(encoding="utf-8"), result)
        self.assertEqual(list(Path.cwd().iterdir()), [self.path.resolve()])

    def test_invalid_entries_leave_readme_unchanged(self):
        for value in ("   ", "A" * 241, "https://example.org"):
            with self.assertRaises(ValueError):
                document_project("Test", "1", value, "Author")
        self.assertEqual(self.path.read_text(encoding="utf-8"), self.before)


class MirrorTests(unittest.TestCase):
    def test_readme_matches_generated_six_column_table(self):
        original = Path("README.md").read_text(encoding="utf-8")
        self.assertIn("| Payload | Version | Description | Last Updated | Source | Download |", original)
        entries = mirror.selected()
        for item in entries:
            self.assertIn(f"[Source]({item['source']}) | [Download]({item['url']})", original)
        with patch.object(Path, "write_text") as write:
            mirror.update_readme(entries)
            write.assert_called_once_with(original, encoding="utf-8")

    def test_restore_missing_entry_in_either_catalog(self):
        files = ("payloads.json", "payloads_v2.json", "README.md", "icons.json")
        originals = {name: Path(name).read_text(encoding="utf-8") for name in files}
        for name in files[:2]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                previous = Path.cwd()
                try:
                    os.chdir(folder)
                    for path, data in originals.items():
                        Path(path).write_text(data, encoding="utf-8")
                    doc = json.loads(originals[name])
                    entries = doc if isinstance(doc, list) else doc["payloads"]
                    removed = entries.pop()
                    catalog.atomic_json(name, doc)
                    add_payload(catalog.payload_id(removed["name"]))
                    for path, data in originals.items():
                        self.assertEqual(Path(path).read_text(encoding="utf-8"), data)
                finally:
                    os.chdir(previous)

    def test_restore_refuses_unknown_or_existing_entry(self):
        for identifier in ("unknown", "shadowmountplus"):
            with self.assertRaises(ValueError):
                add_payload(identifier)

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


if __name__ == '__main__':
    unittest.main()
