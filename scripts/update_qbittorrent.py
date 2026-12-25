"""Update the macOS qBittorrent cask from the latest stable upstream release."""

import argparse
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import Request, urlopen

CASK = Path(__file__).resolve().parents[1] / "Casks/qbittorrent.rb"
RELEASE = "https://sourceforge.net/projects/qbittorrent/rss?path=/qbittorrent-mac"
DOWNLOAD = (
    "https://downloads.sourceforge.net/qbittorrent/qbittorrent-mac/"
    "qbittorrent-{version}/qbittorrent-{version}.dmg"
)


def fetch(url):
    return urlopen(Request(url, headers={"User-Agent": "homebrew-tools-updater"}), timeout=120)


def release_version(feed):
    versions = []
    for item in ET.parse(feed).findall("./channel/item"):
        title = item.findtext("title", "")
        match = re.fullmatch(r"/qbittorrent-mac/qbittorrent-(\d+\.\d+\.\d+)/qbittorrent-\1\.dmg", title)
        if match:
            versions.append(match[1])
    if not versions:
        raise ValueError("No stable macOS disk image found in upstream feed")
    return max(versions, key=lambda version: tuple(map(int, version.split("."))))


def update_cask(content, version, checksum):
    content, versions = re.subn(r'^  version "[^"]+"$', f'  version "{version}"', content, flags=re.M)
    content, hashes = re.subn(r'^  sha256 "[a-f0-9]{64}"$', f'  sha256 "{checksum}"', content, flags=re.M)
    if versions != 1 or hashes != 1:
        raise ValueError("Expected exactly one version and checksum")
    return content


def download_checksum(version):
    digest = hashlib.sha256()
    tail = b""
    with fetch(DOWNLOAD.format(version=version)) as response:
        for chunk in iter(lambda: response.read(1024 * 1024), b""):
            digest.update(chunk)
            tail = (tail + chunk)[-512:]
    # A UDIF disk image has a 512-byte trailer beginning with "koly".
    if len(tail) != 512 or not tail.startswith(b"koly"):
        raise ValueError("Download is not a valid DMG trailer; refusing to update")
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report updates without editing the cask")
    args = parser.parse_args()
    content = CASK.read_text()
    current = re.search(r'^  version "(\d+\.\d+\.\d+)"$', content, re.M)
    if not current:
        raise ValueError("Cannot read current cask version")
    with fetch(RELEASE) as response:
        latest = release_version(response)
    if tuple(map(int, latest.split("."))) <= tuple(map(int, current[1].split("."))):
        print(f"Already up to date: {current[1]}")
        return
    print(f"Update available: {current[1]} -> {latest}")
    if args.check:
        return
    checksum = download_checksum(latest)
    CASK.write_text(update_cask(content, latest, checksum))
    print(f"Updated {CASK.name} to {latest}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        sys.exit(f"Update failed: {error}")
