"""Acceptance check of HUB-TLG-106; see skill_scripts_check.py. Run from the hub root."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_scripts_check  # noqa: E402

if __name__ == "__main__":
    sys.exit(skill_scripts_check.main("HUB-TLG-106"))
