"""Restore one missing catalog entry from the matching local catalog."""
import argparse
import json

from catalog import CATALOG, CATALOG_V2, legacy_entry, payload_icon, save_catalog
from update_payloads import REPO, SOURCES, TAG, update_readme


def reorder_item(item):
    order = ("id", "name", "filename", "url", "source", "source_direct", "asset_pattern",
             "extract_file", "description", "last_update", "version", "category", "checksum", "icon_key",
             "author", "details_url", "release_notes")
    return {**{key: item[key] for key in order if key in item}, **item}


def add_payload(identifier):
    """Use the surviving copy only if all other records agree."""
    if identifier not in SOURCES:
        raise ValueError("Unknown catalog ID")
    entries = json.loads(CATALOG_V2.read_text(encoding="utf-8"))["payloads"]
    legacy = json.loads(CATALOG.read_text(encoding="utf-8"))
    current = {}
    for entry in entries:
        if not entry.get("id") or entry["id"] in current:
            raise ValueError("Duplicate catalog entry")
        current[entry["id"]] = entry
    if not set(current) <= set(SOURCES):
        raise ValueError("Unexpected catalog entry")
    in_v2 = identifier in current
    remaining = list(legacy)
    missing_legacy = False
    for key, entry in current.items():
        expected = legacy_entry(entry)
        try:
            remaining.remove(expected)
        except ValueError:
            if key != identifier:
                raise ValueError("Catalogs disagree on the other entry")
            missing_legacy = True
    if in_v2:
        if remaining or not missing_legacy:
            raise ValueError("Catalogs disagree on the other entry")
    else:
        if len(remaining) != 1 or set(current) != set(SOURCES) - {identifier}:
            raise ValueError("Expected exactly one missing entry across the two catalogs")
        current[identifier] = dict(remaining[0], id=identifier)
    if set(current) != set(SOURCES):
        raise ValueError("Expected exactly one missing entry across the two catalogs")
    item = current[identifier]
    repo, pattern, stem = SOURCES[identifier]
    tag = item["version"]
    source = f"https://github.com/{repo}/releases"
    filename = f"{stem}_{tag}.elf"
    if (item["source"] != source or item["filename"] != filename or
            item["source_direct"] != f"{source}/download/{tag}/{pattern.format(tag=tag)}" or
            item["url"] != f"https://github.com/{REPO}/releases/download/{TAG}/{filename}" or
            not payload_icon(item)):
        raise ValueError("The surviving entry does not match this mirror")
    if in_v2:
        order = list(current)
    else:
        lookup = {json.dumps(legacy_entry(entry), sort_keys=True): key
                  for key, entry in current.items()}
        order = [lookup[json.dumps(entry, sort_keys=True)] for entry in legacy]
    restored = [reorder_item(current[key]) for key in order]
    save_catalog(restored)
    update_readme(restored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier", choices=SOURCES)
    add_payload(parser.parse_args().identifier)
