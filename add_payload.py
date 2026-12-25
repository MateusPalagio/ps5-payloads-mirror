"""Manage README entries or restore a missing record from the other catalog."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import unicodedata

from catalog import CATALOG, CATALOG_V2, legacy_entry, payload_icon, payload_id, save_catalog
from update_payloads import REPO, SOURCES, TAG, update_readme


def directory_cell(label, value, limit):
    text = " ".join(unicodedata.normalize("NFC", value).split())
    if not text or len(text) > limit:
        raise ValueError(f"{label} deve ter entre 1 e {limit} caracteres.")
    if re.search(r"(?i)://|www\.|mailto:|github\.com/", text):
        raise ValueError(f"{label} deve conter apenas texto, sem links.")
    # Keep pipes, Markdown controls and mentions out of the table syntax.
    return "".join(c if c.isalnum() or c in " .,-:()/" else f"&#{ord(c)};" for c in text)


def document_project(name, version, description, credits):
    cells = [
        directory_cell("Nome", name, 80), directory_cell("Versão", version, 40),
        directory_cell("Descrição", description, 240), directory_cell("Créditos", credits, 120),
    ]
    path = Path("README.md")
    start, end = "<!-- PROJECTS_START -->", "<!-- PROJECTS_END -->"
    before, rest = path.read_text(encoding="utf-8").split(start)
    table, after = rest.split(end)
    header, separator, *rows = table.strip().splitlines()
    key = html.unescape(cells[0]).casefold()
    row = "| " + " | ".join(cells) + " |"
    for i, old in enumerate(rows):
        if html.unescape(old.split("|")[1].strip()).casefold() == key:
            rows[i] = row
            break
    else:
        rows.append(row)
    contents = "\n".join([before + start, header, separator, *rows, end + after])
    path.write_text(contents, encoding="utf-8")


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
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("identifier", nargs="?", choices=SOURCES)
    mode.add_argument("--document", action="store_true", help="Update the README from the GitHub form")
    args = parser.parse_args()
    if args.document:
        try:
            document_project(*(os.getenv("PROJECT_" + key, "") for key in
                               ("NAME", "VERSION", "DESCRIPTION", "CREDITS")))
        except ValueError as error:
            parser.error(str(error))
    else:
        add_payload(args.identifier)
