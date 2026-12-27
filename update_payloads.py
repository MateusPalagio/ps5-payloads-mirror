"""Sync the configured GitHub releases without executing their files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone

from catalog import atomic_json, load_catalog, save_catalog

REPO = "MateusPalagio/ps5-payloads-mirror"
TAG = "payloads-mirror"
SOURCES = {
    "shadowmountplus": ("Fenix46/ShadowMountPlus-14.23", "shadowmountplus.elf", "ShadowMountPlus"),
    "kacpers-vicetuner": ("KacperFR/Kacpers-ViceTuner", "KacpersViceTuner_{tag}.elf", "KacpersViceTuner"),
    "kstuff-ng-14.xx": ("Fenix46/kstuff-ng-14.xx", "kstuff.elf", "kstuff-ng-14.xx"),
    "kstuff-ng": ("EchoStretch/kstuff-ng", "kstuff-14xx.elf", "kstuff-ng"),
    "nexhen": ("ItsJokerZz/nexHEN", "nexHEN-PS5.elf", "nexHEN"),
    "ps5-discord-ng": ("geodox/ps5-discord-ng", "ps5-discord-ng.elf", "ps5-discord-ng"),
    "elnino-autoloader": ("eymenhuda/elnino-autoloader", "eymenhuda-elninoautoloader.elf", "ElNinoAutoloader"),
}
OUT = Path("payloads")
STATS = Path("download_stats.json")


def selected():
    entries = load_catalog()
    if len(entries) != len(SOURCES) or {p["id"] for p in entries} != set(SOURCES):
        raise ValueError("Catalog entries do not match the configured sources")
    return entries


def latest(repo):
    headers = {"Accept": "application/vnd.github+json"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def metadata(entry, release):
    repo, pattern, stem = SOURCES[entry["id"]]
    tag = release["tag_name"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", tag):
        raise ValueError(f"Unexpected release tag for {repo}")
    name = pattern.format(tag=tag)
    source = f"https://github.com/{repo}/releases"
    url = f"{source}/download/{tag}/{name}"
    assets = [a for a in release["assets"] if a["name"] == name]
    if len(assets) != 1 or assets[0]["browser_download_url"] != url:
        raise ValueError(f"Expected one official {name} asset from {repo}")
    digest = assets[0].get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError(f"Missing SHA-256 for {name}")
    return {
        "id": entry["id"], "name": entry["name"], "filename": f"{stem}_{tag}.elf",
        "url": url, "source": source, "source_direct": url,
        "description": entry["description"], "last_update": release["published_at"][:10],
        "version": tag, "category": entry["category"], "checksum": digest[7:],
        "icon_key": entry["icon_key"],
        **{key: entry[key] for key in ("author", "details_url", "release_notes") if key in entry},
    }


def download(entry):
    path = OUT / entry["filename"]
    with urllib.request.urlopen(entry["source_direct"], timeout=90) as response:
        data = response.read(32 * 1024 * 1024 + 1)
    if len(data) > 32 * 1024 * 1024 or not data.startswith(b"\x7fELF"):
        raise ValueError(f"Invalid ELF: {path}")
    if hashlib.sha256(data).hexdigest() != entry["checksum"]:
        raise ValueError(f"SHA-256 mismatch: {path}")
    OUT.mkdir(exist_ok=True)
    path.write_bytes(data)
    print(f"SHA-256 OK: {path}")


def update_entry(entry):
    repo = SOURCES[entry["id"]][0]
    try:
        release = latest(repo)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            print(f"Upstream unavailable (404) for {entry['id']}; keeping {entry['filename']}")
            return entry
        raise
    item = metadata(entry, release)
    download(item)
    return item


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True, encoding="utf-8")


def mirror_assets():
    release = json.loads(gh("api", f"repos/{REPO}/releases/tags/{TAG}"))
    return {a["name"]: a for a in release["assets"]}


def stale_assets(assets, entries):
    keep = {p["filename"] for p in entries}
    return [a for name, a in assets.items() if name not in keep and
            any(name.startswith(stem + "_") and name.endswith(".elf")
                for _, _, stem in SOURCES.values())]


def publish(entries):
    current = mirror_assets()
    for item in entries:
        name = item["filename"]
        if current.get(name, {}).get("digest") != "sha256:" + item["checksum"]:
            gh("release", "upload", TAG, str(OUT / name), "--repo", REPO, "--clobber")
    remote = mirror_assets()
    for item in entries:
        asset = remote[item["filename"]]
        if asset["digest"] != "sha256:" + item["checksum"]:
            raise ValueError(f"Mirror digest mismatch: {item['filename']}")
        item["url"] = asset["browser_download_url"]
    stats = json.loads(STATS.read_text(encoding="utf-8"))
    for asset in stale_assets(remote, entries):
        stats[asset["name"]] = {
            "download_count": asset["download_count"],
            "retired_at": datetime.now(timezone.utc).date().isoformat(),
        }
    atomic_json(STATS, stats)


def update_readme(entries):
    path = Path("README.md")
    start, end = "<!-- PAYLOADS_START -->", "<!-- PAYLOADS_END -->"
    before, table = path.read_text(encoding="utf-8").split(start)
    _, after = table.split(end)
    rows = [
        "| Payload | Version | Description | Last Updated | Source | Download |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for p in entries:
        description = p["description"].replace("|", r"\|").replace("\n", " ")
        rows.append(f"| **{p['name']}** | `{p['version']}` | {description} | "
                    f"`{p['last_update']}` | [Source]({p['source']}) | [Download]({p['url']}) |")
    path.write_text(before + start + "\n" + "\n".join(rows) + "\n" + end + after, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--publish", action="store_true", help="Upload and reference verified mirror assets")
    mode.add_argument("--cleanup", action="store_true", help="Retire old files after the catalog push")
    mode.add_argument("--direct", action="store_true", help="Generate initial catalogs with upstream links")
    args = parser.parse_args()
    entries = selected()
    if args.publish or args.cleanup:
        if os.getenv("GITHUB_REPOSITORY") != REPO or os.getenv("GITHUB_REF") != "refs/heads/main":
            parser.error("Remote operations require this fork's main branch")
    if args.cleanup:
        for asset in stale_assets(mirror_assets(), entries):
            gh("api", "-X", "DELETE", f"repos/{REPO}/releases/assets/{asset['id']}")
        return
    updated = [update_entry(entry) for entry in entries]
    if args.publish:
        publish(updated)
    if args.publish or args.direct:
        updated.sort(key=lambda p: p["last_update"], reverse=True)
        save_catalog(updated)
        update_readme(updated)


if __name__ == "__main__":
    main()
