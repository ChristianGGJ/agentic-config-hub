"""Scope files of every W2 work item, read from the specs' owner lines (stdlib only).

The W2 children run in parallel on disjoint files. A check that snapshots the tree to prove a run has no
side effects ignores these paths: they change because a sibling child is working, not because of the run.
"""
import glob
import os
import re

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W2 = ("HUB-TLG-105", "HUB-TLG-106", "HUB-TLG-107", "HUB-TLG-108", "HUB-TLG-109", "HUB-TLG-110", "HUB-TLG-111")


def scope_paths(items=W2):
    paths = set()
    for item in items:
        spec = os.path.join(BASE, "specs", item + ".md")
        if not os.path.isfile(spec):
            continue
        with open(spec, encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("**Files written by the owner:**"):
                    paths.update(re.findall(r"`([^`]+)`", line))
    return paths


def ignorable(path, items=W2):
    """True for a path a sibling child owns, or the engagement's own planning folder."""
    return path in scope_paths(items) or path.startswith("planning/hub-tooling-fixes/")
