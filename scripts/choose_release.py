#!/usr/bin/env python3
"""Choose a released emulator APK, excluding RCs and driver-only releases."""
import json
import re
import sys

def select(releases, requested=""):
    possibilities = []
    for r in releases:
        tag = r["tag_name"]
        if r.get("draft") or r.get("prerelease") or not re.fullmatch(r"[0-9a-f]{9}", tag):
            continue
        if requested and tag != requested:
            continue
        apks = [a for a in r["assets"] if a["name"] == f"azahar-rf-{tag}.apk"
                and a.get("state") == "uploaded"]
        if len(apks) == 1:
            possibilities.append((r, apks[0]))
    if not possibilities:
        raise SystemExit("No matching stable RF APK release; refusing to guess.")
    r, a = max(possibilities, key=lambda pair: pair[0]["published_at"])
    digest = a.get("digest", "")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise SystemExit("Official APK is missing its SHA256 digest.")
    return dict(tag=r["tag_name"], asset=a["name"], sha256=digest[7:],
                published_at=r["published_at"])

if __name__ == "__main__":
    data = json.load(sys.stdin)
    print(json.dumps(select([data] if isinstance(data, dict) else data,
                            sys.argv[1] if len(sys.argv) > 1 else "")))
