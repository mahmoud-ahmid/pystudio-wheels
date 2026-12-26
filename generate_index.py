#!/usr/bin/env python3
"""Generate a PEP 503 Simple Repository index (simple/) from GitHub Releases."""
from __future__ import annotations

import html
import json
import os
import re
import urllib.request
from pathlib import Path

REPO = os.environ.get("WHEELS_REPO", "mahmoud-ahmid/pystudio-wheels")
OUT = Path("simple")


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def pkg_name_from_wheel(filename: str) -> str | None:
    if not filename.endswith(".whl"):
        return None
    parts = filename.split("-")
    if len(parts) < 5:
        return None
    return normalize(parts[0])


def fetch_releases() -> list[dict]:
    url = f"https://api.github.com/repos/{REPO}/releases?per_page=100"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"WARN: could not fetch releases ({e}); keeping existing index.")
        return []


def main() -> None:
    packages: dict[str, list[tuple[str, str]]] = {}

    for rel in fetch_releases():
        for asset in rel.get("assets", []):
            name = asset.get("name", "")
            dl = asset.get("browser_download_url", "")
            pkg = pkg_name_from_wheel(name)
            if pkg and dl:
                packages.setdefault(pkg, []).append((name, dl))

    # Also keep PyCompose release wheel discoverable automatically
    pycompose_url = "https://github.com/mahmoud-ahmid/pycompose/releases/tag/android-arm64-16kb"
    if "pycompose-ui" not in packages:
        print(f"NOTE: Upload pycompose_ui-*.whl to a Release in {REPO} for direct pip install.")

    OUT.mkdir(parents=True, exist_ok=True)

    # Root simple/index.html
    root_links = [
        f'    <a href="{html.escape(pkg)}/">{html.escape(pkg)}</a><br>'
        for pkg in sorted(packages)
    ]
    (OUT / "index.html").write_text(
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'><title>PyStudio Android Wheels</title></head>\n"
        "<body>\n<h1>PyStudio Android arm64-v8a Wheel Index</h1>\n"
        + "\n".join(root_links)
        + "\n</body></html>\n",
        encoding="utf-8",
    )

    # Per-package simple/<pkg>/index.html
    for pkg, items in sorted(packages.items()):
        pdir = OUT / pkg
        pdir.mkdir(parents=True, exist_ok=True)
        links = [
            f'    <a href="{html.escape(url)}">{html.escape(fname)}</a><br>'
            for fname, url in sorted(items)
        ]
        (pdir / "index.html").write_text(
            f"<!DOCTYPE html>\n<html><head><meta charset='utf-8'><title>{html.escape(pkg)}</title></head>\n"
            f"<body>\n<h1>{html.escape(pkg)}</h1>\n"
            + "\n".join(links)
            + "\n</body></html>\n",
            encoding="utf-8",
        )

    print(f"INDEX GENERATED: {len(packages)} package(s) -> {OUT}/")


if __name__ == "__main__":
    main()
