#!/usr/bin/env python3
"""Check whether AUR Conflicts targets exist in a supplied snapshot.

Supplied inputs only (no network): the AUR extended metadata gzip
(packages-meta-ext-v1.json.gz) plus official core/extra/multilib .db
files and/or plain official-names files (one name per line). A
Conflicts target resolves if it is an AUR package name, an AUR
provides name, an official package name, or an official provides
name. Version constraints are parsed but not assessed (presence
estimand, the P175 study classifier with the r2 epoch fix).

Classes: F = at least one supported Conflicts target absent from the
whole inventory; N = all supported targets present and no
unsupported entries; U = no absent target but at least one
unsupported entry alongside supported ones; NOT_DECLARANT = no
supported Conflicts entries (self-conflicts are excluded, as in the
study). Unsupported entries are counted, never guessed.

Epoch versions (name<1:2.0, provides name=1:2.0) are legal Arch
version syntax and are parsed (r2 fix; the frozen study regex
rejected the colon, which changed no pilot/main count and moved
only census N 4360->4362 / entries 6180->6182 on this snapshot).
The strict entry regex still drops provides names it cannot parse
(uppercase virtuals such as X-ABI-VIDEODRV_VERSION). On the
2026-12-27 study snapshot 529 provides names remain loose-only
after the epoch fix; none of the 33 absent main-study targets is
among them (taxonomy audit), but on other snapshots a strict-only
run can over-report F. Pass --loose-provides to include loosely
parsed provides names in the inventory. Conflicts entries
themselves are always parsed with the strict regex, so an
uppercase-virtual conflict is reported unsupported (U), never
guessed. %REPLACES% is not treated as a provider for the absence
estimand, but a replaces+conflicts pair against an old name is
usually deliberate rename/migration semantics: conflicts are
evaluated against installed packages when installing (including a
local file via pacman -U), while replaces separately makes pacman
replace an installed old package during a sync/upgrade; neither
makes the old name installable from the inventory, and the pair is
not by itself evidence of rot; see TAXONOMY_AUDIT.md.

Exit codes: 0 for F/N/U/NOT_DECLARANT results, 2 only for input
errors (missing/corrupt snapshot, package not found, bad arguments).
Missing or corrupt inputs fail closed.
"""
import argparse, gzip, json, re, sys, tarfile

ENTRY_RE = re.compile(r"^([a-z0-9][a-z0-9@._+-]*)(?:(>=|<=|=|>|<)([^\s]+))?$")
LOOSE_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9@._+-]*)(?:(>=|<=|=|>|<)(.+))?$")


class InputError(Exception):
    pass


def parse_entry(entry, loose=False):
    """Return (name, operator, version) or None if unsupported."""
    if not isinstance(entry, str):
        return None
    m = (LOOSE_RE if loose else ENTRY_RE).match(entry.strip())
    return (m.group(1), m.group(2), m.group(3)) if m else None


def load_aur(path):
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise InputError(f"cannot read AUR metadata {path}: {e}")
    if not isinstance(data, list) or not data:
        raise InputError(f"AUR metadata {path} is not a non-empty list")
    if not all(isinstance(r, dict) and r.get("Name") for r in data):
        raise InputError(f"AUR metadata {path} contains records without a Name")
    return data


def load_official_db(path, loose=False):
    names, provides = set(), set()
    try:
        with tarfile.open(path, "r:gz") as tf:
            for member in tf.getmembers():
                if not member.name.endswith("/desc"):
                    continue
                text = tf.extractfile(member).read().decode("utf-8", "replace")
                section = None
                for line in text.splitlines():
                    line = line.strip()
                    if line.startswith("%") and line.endswith("%"):
                        section = line
                    elif line and section == "%NAME%":
                        names.add(line)
                    elif line and section == "%PROVIDES%":
                        p = parse_entry(line, loose=loose)
                        if p:
                            provides.add(p[0])
    except InputError:
        raise
    except Exception as e:
        raise InputError(f"cannot read official db {path}: {e}")
    if not names:
        raise InputError(f"official db {path} contained no packages")
    return names, provides


def load_names_file(path):
    names = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    names.add(line)
    except Exception as e:
        raise InputError(f"cannot read official names file {path}: {e}")
    if not names:
        raise InputError(f"official names file {path} contained no names")
    return names, set()


def build_inventory(aur, official_sources, loose=False):
    inv = {"aur_names": set(), "aur_provides": set(),
           "official_names": set(), "official_provides": set()}
    for r in aur:
        inv["aur_names"].add(r["Name"])
        for e in r.get("Provides") or []:
            p = parse_entry(e, loose=loose)
            if p:
                inv["aur_provides"].add(p[0])
    for names, provides in official_sources:
        inv["official_names"] |= names
        inv["official_provides"] |= provides
    return inv


def check_record(record, all_names):
    """Classify one record exactly as the P175 study classifier does."""
    supported, absent, unsupported = [], [], 0
    for e in record.get("Conflicts") or []:
        p = parse_entry(e)
        if p is None:
            unsupported += 1
            continue
        if p[0] == record.get("Name"):
            continue
        supported.append({"entry": e, "name": p[0],
                          "operator": p[1], "version": p[2]})
        if p[0] not in all_names:
            absent.append(p[0])
    if not supported:
        cls = "NOT_DECLARANT"
    elif absent:
        cls = "F"
    elif unsupported:
        cls = "U"
    else:
        cls = "N"
    return {"name": record.get("Name"), "version": record.get("Version"),
            "maintainer": record.get("Maintainer"), "class": cls,
            "supported": supported, "absent": absent,
            "unsupported_count": unsupported,
            "sensitivity_F": any(".so" not in a for a in absent)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--aur-meta", required=True,
                    help="packages-meta-ext-v1.json.gz (supplied snapshot)")
    ap.add_argument("--official-db", action="append", default=[],
                    help="official repo .db file (repeat for core/extra/multilib)")
    ap.add_argument("--official-names", action="append", default=[],
                    help="plain file of official names/provides, one per line "
                         "(repeatable; alternative or supplement to --official-db)")
    ap.add_argument("--package", help="check a single AUR package by name")
    ap.add_argument("--orphans", action="store_true",
                    help="aggregate over orphaned Conflicts declarants")
    ap.add_argument("--loose-provides", action="store_true",
                    help="include loosely parsed provides (uppercase/epoch/.so)")
    ap.add_argument("--timeout", type=float, default=30.0,
                    help="reserved; supplied-file mode performs no network I/O, "
                         "so no timeout is ever consumed")
    args = ap.parse_args(argv)
    if bool(args.package) == bool(args.orphans):
        ap.error("give exactly one of --package or --orphans")
    if not args.official_db and not args.official_names:
        ap.error("give at least one --official-db or --official-names file; "
                 "refusing to judge absence without the official inventory")
    if args.timeout <= 0:
        ap.error("--timeout must be positive")
    try:
        aur = load_aur(args.aur_meta)
        official = [load_official_db(p, loose=args.loose_provides)
                    for p in args.official_db]
        official += [load_names_file(p) for p in args.official_names]
    except InputError as e:
        print(json.dumps({"error": str(e)}))
        return 2
    inv = build_inventory(aur, official, loose=args.loose_provides)
    all_names = set().union(*inv.values())
    if args.package:
        rec = next((r for r in aur if r.get("Name") == args.package), None)
        if rec is None:
            print(json.dumps({"error": f"package not in snapshot: {args.package}"}))
            return 2
        print(json.dumps(check_record(rec, all_names), indent=1))
        return 0
    counts = {"F": 0, "N": 0, "U": 0}
    supported_entries = absent_entries = sensitivity_f = 0
    f_units = []
    for r in aur:
        if r.get("Maintainer") is not None:
            continue
        res = check_record(r, all_names)
        if res["class"] == "NOT_DECLARANT":
            continue
        counts[res["class"]] += 1
        supported_entries += len(res["supported"])
        absent_entries += len(res["absent"])
        sensitivity_f += bool(res["sensitivity_F"])
        if res["class"] == "F":
            f_units.append({"name": res["name"], "absent": res["absent"]})
    total = sum(counts.values())
    print(json.dumps({
        "orphan_declarants": total,
        "counts": counts,
        "conclusive": counts["F"] + counts["N"],
        "rate_F": f"{counts['F']}/{total}" if total else None,
        "bounds_F": [f"{counts['F']}/{total}",
                     f"{counts['F'] + counts['U']}/{total}"] if total else None,
        "sensitivity_F": sensitivity_f,
        "supported_entries": supported_entries,
        "absent_entries": absent_entries,
        "inventory_size": len(all_names),
        "f_units": f_units,
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
