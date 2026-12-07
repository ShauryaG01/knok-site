#!/usr/bin/env python3
"""Normalize the exported root's metadata, without rebuilding the map overlay.

The map export is also served at /. Its map-route metadata must not leak into
the homepage. Patch both HTML and Next's serialized metadata so hydration keeps
the same canonical. Never touch navigation URLs or the /map page itself.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT_URL = "https://knok.work/"
ALLOWED_OLD = ("/map", "/map/", "https://knok.work/map", "https://knok.work/map/", ROOT_URL)


def normalize_homepage(html: str) -> str:
    pattern = r'<link\b(?=[^>]*\brel=[\"\']canonical[\"\'])[^>]*>'
    tags = list(re.finditer(pattern, html, re.I))
    if len(tags) != 1:
        raise ValueError(f"Expected exactly one homepage canonical, found {len(tags)}")
    tag = tags[0].group()
    href = re.search(r'\bhref=([\"\'])(.*?)\1', tag)
    if not href or href.group(2) not in ALLOWED_OLD:
        raise ValueError("Unexpected canonical; refusing an unreviewed rewrite")
    fixed = tag[:href.start(2)] + ROOT_URL + tag[href.end(2):]
    html = html[:tags[0].start()] + fixed + html[tags[0].end():]

    def fix_og(match):
        tag = match.group()
        content = re.search(r'\bcontent=([\"\'])(.*?)\1', tag)
        if not content or content.group(2) not in ALLOWED_OLD:
            raise ValueError("Unexpected homepage og:url")
        return tag[:content.start(2)] + ROOT_URL + tag[content.end(2):]

    html = re.sub(r'<meta\b(?=[^>]*\bproperty=[\"\']og:url[\"\'])[^>]*>', fix_og, html, flags=re.I)
    for old in ALLOWED_OLD:
        for key, name, value_key in (("rel", "canonical", "href"), ("property", "og:url", "content")):
            before = json.dumps({key: name, value_key: old}, separators=(",", ":"))
            after = json.dumps({key: name, value_key: ROOT_URL}, separators=(",", ":"))
            html = html.replace(before, after)
            html = html.replace(json.dumps(before)[1:-1], json.dumps(after)[1:-1])
    return html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write the reviewed normalization")
    parser.add_argument("--path", type=Path, default=Path(__file__).resolve().parents[1] / "output/index.html")
    args = parser.parse_args()
    original = args.path.read_text(encoding="utf-8")
    normalized = normalize_homepage(original)
    if original == normalized:
        print("Homepage metadata already correct")
        return 0
    if not args.apply:
        print("Homepage metadata needs normalization (check only)")
        return 1
    args.path.write_text(normalized, encoding="utf-8")
    print("Homepage canonical and og:url normalized in HTML and serialized metadata")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
