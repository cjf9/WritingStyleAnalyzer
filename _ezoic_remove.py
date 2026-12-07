# -*- coding: utf-8 -*-
"""Remove every Ezoic / gatekeeper-consent script block from all HTML pages.

Idempotent: pages with no Ezoic reference are reported as clean and untouched.
Usage:
    python _ezoic_remove.py            # all pages
    python _ezoic_remove.py index.html # only the listed pages
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# Exact 9-line block inserted by the "add ezoic header scripts" step.
BLOCK = """    <!-- Ezoic privacy + header scripts (Step 2) -->
    <script data-cfasync="false" src="https://cmp.gatekeeperconsent.com/min.js"></script>
    <script data-cfasync="false" src="https://the.gatekeeperconsent.com/cmp.min.js"></script>
    <script async src="//www.ezojs.com/ezoic/sa.min.js"></script>
    <script>
        window.ezstandalone = window.ezstandalone || {};
        ezstandalone.cmd = ezstandalone.cmd || [];
    </script>
    <script src="//ezoicanalytics.com/analytics.js"></script>
"""

MARKERS = ("ezojs.com", "ezoicanalytics.com", "gatekeeperconsent.com", "ezstandalone")


def process(path):
    raw = open(path, "rb").read()
    s = raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in s else "\n"

    if not any(m in s for m in MARKERS):
        return "clean"

    block = BLOCK.replace("\n", nl)
    if block in s:
        s = s.replace(block, "", 1)
        removed = "block"
    else:
        # Fallback: drop any line that carries an Ezoic marker.
        kept, dropped = [], 0
        for line in s.split(nl):
            if any(m in line for m in MARKERS):
                dropped += 1
                continue
            kept.append(line)
        s = nl.join(kept)
        removed = "lines=%d" % dropped

    open(path, "wb").write(s.encode("utf-8"))
    return removed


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
