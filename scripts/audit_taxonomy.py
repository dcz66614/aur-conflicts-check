#!/usr/bin/env python3
"""Print the taxonomy audit of the 24 main F units (see TAXONOMY_AUDIT.md).

Reuses the recount machinery in verify.py; read-only over the raw
study snapshot.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify


def main():
    aur, universe, _official, loose_only, groups, bases, replaces = \
        verify.load_snapshot()
    decl = verify.declarants(aur, universe)
    tax = verify.taxonomy(decl[36:276], aur, universe, loose_only,
                          groups, bases, replaces)
    print(json.dumps(tax, indent=1))
    print("\nmain F units (declarant -> absent targets):")
    for u in decl[36:276]:
        if u["class"] == "F":
            print(f"  {u['name']} -> {', '.join(u['absent'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
