#!/usr/bin/env python3
"""Generate a PEP 503 Simple Repository index (simple/) from GitHub Releases."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = os.environ.get("WHEELS_REPO", "mahmoud-ahmid/pystudio-wheels")
OUT = Path("simple")
NEXT_LINK_RE = re.compile(r'<([^>]+)>;\s*rel="next"')


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def pkg_name_from_wheel(filename: str) -> str | None:
    if not filename.endswith(".whl"):
        return None
    parts = filename.split("-")
    if len(parts) < 5:
        return None
    return normalize(parts[0])


def sha256_from_asset(asset: dict) -> str | None:
    digest = asset.get("digest") or ""
    if isinstance(digest, str) and digest.startswith("sha256:"):
        hex_part = digest.split(":", 1)[1].strip().lower()
        if re.fullmatch(r"[0-9a-f]{64}", hex_part):
            return hex_part
    return None


def fetch_releases() -> list[dict]:
    url: str | None = f"https://api.github.com/repos/{REPO}/releases?per_page=100"
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"

    releases: list[dict] = []
    while url:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            page = json.loads(resp.read().decode("utf-8"))
            if isinstance(page, list):
                releases.extend(page)
            link_header = resp.headers.get("Link", "")
            m = NEXT_LINK_RE.search(link_header)
            url = m.group(1) if m else None
    return releases


def main() -> None:
    try:
        releases = fetch_releases()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        print(f"ERROR: failed to fetch releases ({e}); keeping existing {OUT}/.", file=sys.stderr)
        if OUT.exists() and (OUT / "index.html").exists():
            sys.exit(1)
        raise

    packages: dict[str, list[tuple[str, str, str | None]]] = {}
    for rel in releases:
        if rel.get("draft"):
            continue
        for asset in rel.get("assets", []):
            name = asset.get("name", "")
            dl = asset.get("browser_download_url", "")
            pkg = pkg_name_from_wheel(name)
            if pkg and dl:
                packages.setdefault(pkg, []).append((name, dl, sha256_from_asset(asset)))

    tmp_out = Path("simple_tmp")
    if tmp_out.exists():
        shutil.rmtree(tmp_out)
    tmp_out.mkdir(parents=True, exist_ok=True)

    root_links = [
        f'    <a href="{html.escape(pkg)}/">{html.escape(pkg)}</a><br>'
        for pkg in sorted(packages)
    ]
    body_content = "\n".join(root_links) if root_links else "    <p>No wheels published yet.</p>"
    (tmp_out / "index.html").write_text(
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'><title>PyStudio Android Wheels</title></head>\n"
        "<body>\n<h1>PyStudio Android arm64-v8a Wheel Index</h1>\n"
        f"{body_content}\n"
        "</body></html>\n",
        encoding="utf-8",
    )

    for pkg, items in sorted(packages.items()):
        pdir = tmp_out / pkg
        pdir.mkdir(parents=True, exist_ok=True)
        links = []
        for fname, url, sha256 in sorted(items, key=lambda x: x[0]):
            href = f"{url}#sha256={sha256}" if sha256 else url
            req_py = ' data-requires-python="&gt;=3.14"' if "cp314" in fname else ""
            links.append(
                f'    <a href="{html.escape(href)}"{req_py}>{html.escape(fname)}</a><br>'
            )
        (pdir / "index.html").write_text(
            f"<!DOCTYPE html>\n<html><head><meta charset='utf-8'><title>{html.escape(pkg)}</title></head>\n"
            f"<body>\n<h1>{html.escape(pkg)}</h1>\n"
            + "\n".join(links)
            + "\n</body></html>\n",
            encoding="utf-8",
        )

    if OUT.exists():
        shutil.rmtree(OUT)
    tmp_out.rename(OUT)
    print(f"INDEX GENERATED: {len(packages)} package(s) -> {OUT}/")


if __name__ == "__main__":
    main()
