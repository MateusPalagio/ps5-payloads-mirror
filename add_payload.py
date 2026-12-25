"""Restore one missing catalog entry from the matching local catalog."""
import argparse
import json

from catalog import CATALOG, CATALOG_V2, legacy_entry, payload_icon, payload_id, save_catalog
from update_payloads import REPO, SOURCES, TAG, update_readme


def reorder_item(item):
    order = ("id", "name", "filename", "url", "source", "source_direct", "asset_pattern",
             "extract_file", "description", "last_update", "version", "category", "checksum", "icon_key")
    return {**{key: item[key] for key in order if key in item}, **item}


def add_payload(identifier):
    """Use the surviving copy only if all other records agree."""
    if identifier not in SOURCES:
        raise ValueError("Unknown catalog ID")
    entries = json.loads(CATALOG_V2.read_text(encoding="utf-8"))["payloads"]
    legacy = json.loads(CATALOG.read_text(encoding="utf-8"))
    current = {p["id"]: p for p in entries}
    older = {payload_id(p["name"]): p for p in legacy}
    if len(current) != len(entries) or len(older) != len(legacy):
        raise ValueError("Duplicate catalog entry")
    if current.keys() ^ older.keys() != {identifier} or current.keys() | older.keys() != set(SOURCES):
        raise ValueError("Expected exactly one missing entry across the two catalogs")
    for key in current.keys() & older.keys():
        if legacy_entry(current[key]) != older[key]:
            raise ValueError("Catalogs disagree on the other entry")
    if identifier not in current:
        current[identifier] = dict(older[identifier], id=identifier)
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
    restored = [reorder_item(current[key]) for key in SOURCES]
    restored.sort(key=lambda p: p["last_update"], reverse=True)
    save_catalog(restored)
    update_readme(restored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier", choices=SOURCES)
    add_payload(parser.parse_args().identifier)
