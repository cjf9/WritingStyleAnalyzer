# -*- coding: utf-8 -*-
"""Remove the old HilltopAds in-page banner snippet from every HTML page.

Matches the injected block regardless of tag formatting, and reports pages
that still carry an unexpected ad reference so nothing is silently left behind.

Usage:
    python _ads_remove.py            # all pages
    python _ads_remove.py index.html # only the listed pages
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

MARKER = "embellishedcoffee.com"

# The whole injected block: the wrapping <script> ... </script> that carries the marker.
BLOCK_RE = re.compile(
    r"[ \t]*<script>\s*\(function\(erwpb\)\{.*?\}\)\(\{\}\)\s*</script>[ \t]*\r?\n?",
    re.S,
)
# Any other leftover ad reference that this script does not understand.
LEFTOVER = ("erwpb", "bvXiV", "bauval.org", "adsbygoogle")


def process(path):
    raw = open(path, "rb").read()
    s = raw.decode("utf-8")

    if MARKER not in s:
        return "clean"

    s, n = BLOCK_RE.subn("", s)
    if n == 0:
        return "UNMATCHED"
    if any(m in s for m in LEFTOVER):
        note = "removed+leftover"
    else:
        note = "removed=%d" % n

    open(path, "wb").write(s.encode("utf-8"))
    return note


def main():
    targets = sys.argv[1:]
    paths = []
    if targets:
        for rel in targets:
            paths.append((rel, os.path.join(ROOT, rel)))
    else:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = sorted(d for d in dirnames if d not in (".git", "node_modules", ".claude", "__pycache__"))
            for name in sorted(filenames):
                if name.lower().endswith(".html"):
                    p = os.path.join(dirpath, name)
                    paths.append((os.path.relpath(p, ROOT), p))

    counts = {}
    for rel, p in paths:
        status = process(p)
        counts[status] = counts.get(status, 0) + 1
        if status != "clean":
            print("%-46s %s" % (rel, status))
    print("---")
    print("total:", len(paths), "summary:", counts)


if __name__ == "__main__":
    main()
