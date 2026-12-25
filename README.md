# VeryLongDelay's Homebrew Tools

This repository contains the Homebrew tools for VeryLongDelay.

## Installation

Install homebrew if you haven't already:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Add the tap:

```bash
brew tap VeryLongDelay/tools
```

Install uv with Homebrew

```bash
brew install uv
```

Or install the development tools from this checkout with `brew bundle`.

## qBittorrent

On macOS Ventura or newer, install the tap's cask with

```bash
brew install --cask verylongdelay/tools/qbittorrent
```

Homebrew disabled its upstream cask because the app fails the macOS Gatekeeper
check. This tap uses the upstream release checksum. Review the app's provenance
and macOS security warnings before opening it.

The scheduled qBittorrent workflow checks the upstream macOS download feed every
six hours. macOS images can arrive after the source release. The updater
calculates the cask checksum from the downloaded disk image. To check or update
locally with uv

```bash
uv run --no-project --python 3.13 scripts/update_qbittorrent.py --check
uv run --no-project --python 3.13 scripts/update_qbittorrent.py
```
