#!/usr/bin/env python3
"""Verify P175 establishment by recounting from the raw study snapshot.

Recounts pilot (hash-order 1-36), main (37-276, no pooling) and the
full orphan-declarant census directly from
~/workspace/p175-silent-contract/raw/ (aur-meta.json.gz + official
core/extra/multilib .db), with a classifier reimplemented here from
the frozen protocol, and asserts every headline number. Also runs
the taxonomy audit of the 24 main F units, the CLI aggregate/smoke
checks against the same raw snapshot, and the unit tests.
Fails closed (exit 1) on any mismatch or missing input.
"""
import gzip, hashlib, json, math, os, re, subprocess, sys, tarfile

EST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(EST, "study") if os.path.isdir(os.path.join(EST, "study")) else os.path.expanduser("~/workspace/p175-silent-contract")
RAW = os.path.join(STUDY, "raw")
ENTRY_RE = re.compile(r"^([a-z0-9][a-z0-9@._+-]*)(?:(>=|<=|=|>|<)([^\s]+))?$")  # r2 epoch fix
LOOSE_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9@._+-]*)(?:(>=|<=|=|>|<)(.+))?$")
SUFFIXES = ["-git-alpha-bin", "-git-alpha-git", "-git-alpha", "-git-bin",
            "-alpha-bin", "-alpha", "-git", "-bin", "-svn", "-hg",
            "-vst3-bin", "-dkms-git", "-patched", "-x", "-gtk2", "-gtk3"]


def parse(entry, loose=False):
    if not isinstance(entry, str):
        return None
    m = (LOOSE_RE if loose else ENTRY_RE).match(entry.strip())
    return m.group(1) if m else None


def classify(entries, universe, selfname=""):
    sup, absent, uns = [], [], 0
    for e in entries or []:
        p = parse(e)
        if p is None:
            uns += 1
            continue
        if p == selfname:
            continue
        sup.append({"entry": e, "name": p})
        if p not in universe:
            absent.append(p)
    if not sup:
        return "NOT_DECLARANT", sup, absent, uns
    return ("F" if absent else ("U" if uns else "N")), sup, absent, uns


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / d, (c + m) / d


def stem(s):
    for suf in sorted(SUFFIXES, key=len, reverse=True):
        if s.endswith(suf):
            return s[:-len(suf)]
    return s


def load_snapshot():
    aur = json.load(gzip.open(os.path.join(RAW, "aur-meta.json.gz"), "rt"))
    universe, loose_only, groups, bases, replaces = set(), set(), set(), set(), set()
    for r in aur:
        if r.get("Name"):
            universe.add(r["Name"])
        if r.get("PackageBase"):
            bases.add(r["PackageBase"])
        groups |= set(r.get("Groups") or [])
        for e in r.get("Provides") or []:
            p = parse(e)
            if p:
                universe.add(p)
            p = parse(e, loose=True)
            if p:
                loose_only.add(p)
        for e in r.get("Replaces") or []:
            p = parse(e, loose=True)
            if p:
                replaces.add(p)
    official = {}
    for repo in ("core", "extra", "multilib"):
        names, prov = set(), set()
        with tarfile.open(os.path.join(RAW, repo + ".db"), "r:gz") as tf:
            for mem in tf.getmembers():
                if not mem.name.endswith("/desc"):
                    continue
                sec = None
                for line in tf.extractfile(mem).read().decode(
                        "utf-8", "replace").splitlines():
                    line = line.strip()
                    if line.startswith("%") and line.endswith("%"):
                        sec = line
                        continue
                    if not line:
                        continue
                    if sec == "%NAME%":
                        names.add(line)
                    elif sec == "%PROVIDES%":
                        p = parse(line)
                        if p:
                            prov.add(p)
                        p = parse(line, loose=True)
                        if p:
                            loose_only.add(p)
                    elif sec == "%GROUPS%":
                        groups.add(line)
                    elif sec == "%REPLACES%":
                        p = parse(line, loose=True)
                        if p:
                            replaces.add(p)
        official[repo] = [len(names), len(prov)]
        universe |= names | prov
        loose_only |= names
    loose_only -= universe
    return aur, universe, official, loose_only, groups, bases, replaces


def declarants(aur, universe):
    decl = []
    for r in aur:
        if r.get("Maintainer") is not None:
            continue
        cls, sup, absent, uns = classify(r.get("Conflicts"), universe, r["Name"])
        if cls == "NOT_DECLARANT":
            continue
        decl.append({"name": r["Name"], "version": r.get("Version"),
                     "class": cls, "supported": sup, "absent": absent,
                     "unsupported": uns,
                     "sens_F": any(".so" not in a for a in absent),
                     "hash": hashlib.sha256(
                         ("p175:" + r["Name"]).encode()).hexdigest()})
    decl.sort(key=lambda x: x["hash"])
    return decl


def tally(units):
    return {
        "F": sum(u["class"] == "F" for u in units),
        "N": sum(u["class"] == "N" for u in units),
        "U": sum(u["class"] == "U" for u in units),
        "sens": sum(u["sens_F"] for u in units),
        "entries": sum(len(u["supported"]) for u in units),
        "absent": sum(len(u["absent"]) for u in units),
    }


def taxonomy(main, aur, universe, loose_only, groups, bases, replaces):
    """Audit the absent targets of the main F units."""
    by_name = {r["Name"]: r for r in aur}
    lower = {x.lower() for x in universe | loose_only}
    f_units = [u for u in main if u["class"] == "F"]
    absent = [a for u in f_units for a in u["absent"]]
    replaces_entries = [a for a in absent if a in replaces]
    replaces_units = [u["name"] for u in f_units
                      if u["absent"] and all(a in replaces for a in u["absent"])]
    return {
        "f_units": len(f_units),
        "absent_entries": len(absent),
        "absent_distinct": len(set(absent)),
        "soname": sum(".so" in a for a in absent),
        "case_variant": sum(a.lower() in lower and a not in universe
                            for a in absent),
        "loose_provides_only": sum(a in loose_only for a in absent),
        "group_name": sum(a in groups for a in absent),
        "packagebase_only": sum(a in bases for a in absent),
        "replaces_only_entries": len(replaces_entries),
        "replaces_only_names": sorted(set(replaces_entries)),
        "replaces_flip_units": sorted(replaces_units),
        "stem_variant_entries": sum(
            stem(a) == stem(u["name"]) for u in f_units for a in u["absent"]),
        "non_stem_entries": sum(
            stem(a) != stem(u["name"]) for u in f_units for a in u["absent"]),
        "absent_in_own_depends": sum(
            any(parse(e, loose=True) == a
                for e in (by_name[u["name"]].get("Depends") or []))
            for u in f_units for a in u["absent"]),
        "absent_in_own_optdepends": sum(
            any(parse(e, loose=True) == a
                for e in (by_name[u["name"]].get("OptDepends") or []))
            for u in f_units for a in u["absent"]),
        "absent_in_own_provides": sum(
            any(parse(e, loose=True) == a
                for e in (by_name[u["name"]].get("Provides") or []))
            for u in f_units for a in u["absent"]),
        "absent_in_own_replaces": sum(
            any(parse(e, loose=True) == a
                for e in (by_name[u["name"]].get("Replaces") or []))
            for u in f_units for a in u["absent"]),
        "main_distinct_packagebases": len(
            {by_name[u["name"]].get("PackageBase") for u in main}),
        "f_distinct_packagebases": len(
            {by_name[u["name"]].get("PackageBase") for u in f_units}),
    }


def main():
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok)))
        print(("PASS " if ok else "FAIL ") + name +
              (f"  [{detail}]" if detail else ""))

    pilot_s = json.load(open(os.path.join(STUDY, "summary.json")))
    main_s = json.load(open(os.path.join(STUDY, "main_summary.json")))
    pilot_saved = json.load(open(os.path.join(RAW, "pilot_units.json")))
    main_saved = json.load(open(os.path.join(RAW, "main_units.json")))
    controls_saved = json.load(open(os.path.join(RAW, "controls.json")))
    replay_saved = json.load(open(os.path.join(RAW, "replay.json")))

    aur, universe, official, loose_only, groups, bases, replaces = \
        load_snapshot()
    decl = declarants(aur, universe)
    pilot, main_units = decl[:36], decl[36:276]
    pt, mt, ct = tally(pilot), tally(main_units), tally(decl)
    lo, hi = wilson(mt["F"], 240)
    tax = taxonomy(main_units, aur, universe, loose_only, groups, bases,
                   replaces)
    print("taxonomy:", json.dumps(tax, indent=1))
    print(f"wilson95 main: [{lo:.6f}, {hi:.6f}]")

    check("AUR records 131732", len(aur) == 131732 == pilot_s["mods_aur_records"])
    check("universe epoch-fixed 182068 (frozen strict 182063)", len(universe) == 182068 and pilot_s["universe"] == 182063)
    check("official sizes core/extra/multilib",
          official == {"core": [300, 352], "extra": [15362, 7071],
                       "multilib": [184, 179]},
          str(official))
    check("declarants epoch-fixed 4873 (frozen 4871), pilot/main positions unchanged",
          len(decl) == 4873 and pilot_s["declarants"] == 4871)
    check("pilot recount F6 N30 U0 sens6 entries45 absent6",
          pt == {"F": 6, "N": 30, "U": 0, "sens": 6,
                 "entries": 45, "absent": 6}, str(pt))
    check("pilot matches saved units",
          [(u["name"], u["class"], u["absent"]) for u in pilot]
          == [(u["name"], u["class"], u["absent"]) for u in pilot_saved])
    check("pilot GO gates", pilot_s["GO"] is True and pt["F"] >= 3
          and pt["sens"] >= 3 and pt["F"] + pt["N"] >= 33)
    check("main recount F24 N215 U1 sens24 entries304 absent33",
          mt == {"F": 24, "N": 215, "U": 1, "sens": 24,
                 "entries": 304, "absent": 33}, str(mt))
    check("main matches saved units (positions 37-276, no pooling)",
          [(u["name"], u["class"], u["absent"]) for u in main_units]
          == [(u["name"], u["class"], u["absent"]) for u in main_saved])
    check("main summary agrees", main_s == {
        "main_F": 24, "main_N": 215, "main_U": 1, "main_conclusive": 239,
        "main_bounds": ["24/240", "25/240"], "main_sensitivity_F": 24,
        "main_supported": 304, "main_absent_entries": 33,
        "census_F": 503, "census_n": 4871})
    check("census epoch-fixed F503 N4362 U8 sens503 entries6182 absent630",
          ct == {"F": 503, "N": 4362, "U": 8, "sens": 503,
                 "entries": 6182, "absent": 630}, str(ct))
    check("wilson95 main 6.81%-14.45%",
          round(lo, 4) == 0.0681 and round(hi, 4) == 0.1445,
          f"{lo:.4f}-{hi:.4f}")
    check("controls 12/12 saved and recomputed",
          len(controls_saved) == 12 and all(c["pass"] for c in controls_saved)
          and all(classify(c["entries"], {"git", "python", "java-runtime"},
                           "selfpkg")[0] == c["expected"]
                  for c in controls_saved))
    by_name = {r["Name"]: r for r in aur}
    check("replay 6/6 recomputed from raw snapshot",
          len(replay_saved) == 6 and all(r["exact"] for r in replay_saved)
          and all(classify(by_name[u["name"]].get("Conflicts"), universe,
                           u["name"])[0] == u["class"]
                  and classify(by_name[u["name"]].get("Conflicts"), universe,
                               u["name"])[2] == u["absent"]
                  for u in pilot[:6]))
    check("taxonomy: 24 F units, 33 absent, all distinct",
          tax["f_units"] == 24 and tax["absent_entries"] == 33
          and tax["absent_distinct"] == 33)
    check("taxonomy: soname0 case0 loose0 group0 packagebase0",
          tax["soname"] == tax["case_variant"] == tax["loose_provides_only"]
          == tax["group_name"] == tax["packagebase_only"] == 0)
    check("taxonomy: replaces-only 6 entries, 5 flip units if expanded",
          tax["replaces_only_entries"] == 6
          and len(tax["replaces_flip_units"]) == 5,
          ",".join(tax["replaces_only_names"]))
    check("taxonomy: stem-variant 18 + non-stem 15 = 33 (name similarity only)",
          tax["stem_variant_entries"] == 18
          and tax["non_stem_entries"] == 15)
    check("taxonomy extras: absent in own depends/optdepends/provides 0, replaces 3",
          tax["absent_in_own_depends"] == tax["absent_in_own_optdepends"]
          == tax["absent_in_own_provides"] == 0
          and tax["absent_in_own_replaces"] == 3)
    check("taxonomy: PackageBase main 230 distinct, F 24 distinct",
          tax["main_distinct_packagebases"] == 230
          and tax["f_distinct_packagebases"] == 24)
    check("loose-only provides inventory 529 after epoch fix (534 frozen)", len(loose_only) == 529)

    def sha256_file(path):
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    check("snapshot hashes aur/core/extra/multilib + protocol",
          sha256_file(os.path.join(RAW, "aur-meta.json.gz"))
          == "ae073f3a2cd66213fba10a8409cb2d5f78042ea21773f0e567e1a6205dfe2d8c"
          and sha256_file(os.path.join(RAW, "core.db"))
          == "0afbb43cfc04b4d676e626015756d2f7af6dc87c418e4f00c5d622859e9396c2"
          and sha256_file(os.path.join(RAW, "extra.db"))
          == "a24b44097c1a33ba489af1baf26b1558426cf0107edcb5832fb70df85b6ca0ad"
          and sha256_file(os.path.join(RAW, "multilib.db"))
          == "b3084b83f29a348824fb7d66eae7be1283485bef7710042b9b4109a836fd0567"
          and sha256_file(os.path.join(STUDY, "PILOT_PROTOCOL.md"))
          == "37f71e0055834b9874993cc0ff24e6708990e50c9857e99035ea7ea65f7f510c")
    maintained = []
    for r in aur:
        if r.get("Maintainer") is None:
            continue
        cls, sup, absent, uns = classify(r.get("Conflicts"), universe, r["Name"])
        if cls != "NOT_DECLARANT":
            maintained.append({"class": cls, "supported": sup,
                               "absent": absent,
                               "sens_F": any(".so" not in a for a in absent)})
    mt2 = tally(maintained)
    check("maintained baseline census epoch-fixed F4628/45730 (10.1%)",
          len(maintained) == 45730 and mt2["F"] == 4628
          and mt2["N"] == 41023 and mt2["U"] == 79, str(mt2))

    # CLI aggregate + smoke against the same raw snapshot
    cli = os.path.join(EST, "src", "aur_conflicts_check.py")
    base_cmd = [sys.executable, cli, "--aur-meta",
                os.path.join(RAW, "aur-meta.json.gz"),
                "--official-db", os.path.join(RAW, "core.db"),
                "--official-db", os.path.join(RAW, "extra.db"),
                "--official-db", os.path.join(RAW, "multilib.db")]
    r = subprocess.run(base_cmd + ["--orphans"], capture_output=True,
                       text=True, timeout=600)
    agg = json.loads(r.stdout) if r.returncode == 0 else {}
    check("CLI aggregate census epoch-fixed 503/4873 F, 4362 N, 8 U",
          r.returncode == 0 and agg.get("orphan_declarants") == 4873
          and agg.get("counts") == {"F": 503, "N": 4362, "U": 8}
          and agg.get("supported_entries") == 6182
          and agg.get("absent_entries") == 630
          and agg.get("inventory_size") == 182068,
          str({k: agg.get(k) for k in
               ("orphan_declarants", "counts", "rate_F")}))
    r = subprocess.run(base_cmd + ["--package", "pylote-git"],
                       capture_output=True, text=True, timeout=600)
    smoke = json.loads(r.stdout) if r.returncode == 0 else {}
    check("CLI smoke pylote-git F absent [pylote]",
          smoke.get("class") == "F" and smoke.get("absent") == ["pylote"])
    r = subprocess.run(base_cmd + ["--package", "xf86-video-rendition"],
                       capture_output=True, text=True, timeout=600)
    smoke_u = json.loads(r.stdout) if r.returncode == 0 else {}
    check("CLI smoke xf86-video-rendition U (the one main U)",
          smoke_u.get("class") == "U"
          and smoke_u.get("unsupported_count") == 2)

    for rel in ["README.md", "RESULTS_SUMMARY.md", "TAXONOMY_AUDIT.md",
                "summary.json", "BRIEF.md", "paper/paper.tex",
                "src/aur_conflicts_check.py", "tests/test_cli.py",
                "scripts/verify.py"]:
        check(f"exists {rel}", os.path.exists(os.path.join(EST, rel)))
    handoff = os.path.join(EST, "handoff", "final-review-r3")
    files = sorted(os.listdir(handoff)) if os.path.isdir(handoff) else []
    check("handoff flat <=10 files incl BRIEF.md",
          0 < len(files) <= 10 and "BRIEF.md" in files
          and all(os.path.isfile(os.path.join(handoff, f)) for f in files),
          ",".join(files))
    brief = open(os.path.join(handoff, "BRIEF.md"), encoding="utf-8").read() \
        if "BRIEF.md" in files else ""
    check("BRIEF asks FINAL_VERDICT and ends with required line",
          "FINAL_VERDICT: PASS" in brief and brief.rstrip().endswith(
              "请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。"))
    est_summary = json.load(open(os.path.join(EST, "summary.json")))
    # r3: replaces sensitivities + 276 zero-flip, recomputed
    def repl_sens(units):
        flips = [u for u in units if u["class"] == "F" and u["absent"]
                 and all(a in replaces for a in u["absent"])]
        return sum(u["class"] == "F" for u in units) - len(flips), len(flips)
    check("replaces sensitivity pilot5 main19 census433/70 maintained3999/629",
          repl_sens(pilot) == (5, 1) and repl_sens(main_units) == (19, 5)
          and repl_sens(decl) == (433, 70)
          and repl_sens(maintained) == (3999, 629))
    check("276 sampled zero flip loose/group/packagebase",
          all(not (u["class"] == "F" and u["absent"] and all(
              a in extra for a in u["absent"]))
              for extra in (loose_only, groups, bases,
                            loose_only | groups | bases)
              for u in decl[:276]))
    cd = est_summary["census_descriptive"]; mb = est_summary["maintained_baseline_census"]; tx = est_summary["taxonomy_main_F"]
    check("summary census_descriptive epoch-fixed sums to n",
          (cd["F"], cd["N"], cd["U"], cd["n"]) == (503, 4362, 8, 4873)
          and cd["F"] + cd["N"] + cd["U"] == cd["n"]
          and cd["replaces_sensitivity_F"] == 433)
    check("summary maintained_baseline + taxonomy agree recount",
          (mb["F"], mb["N"], mb["U"], mb["n"], mb["replaces_sensitivity_F"])
          == (4628, 41023, 79, 45730, 3999)
          and tx["absent_entries"] == tax["absent_entries"]
          and tx["stem_variant_entries"] == tax["stem_variant_entries"]
          and tx["absent_in_own_replaces"] == tax["absent_in_own_replaces"]
          and tx["sampled_276_loose_group_packagebase_flip_units"] == 0)
    check("summary official .db hashes recorded",
          est_summary["snapshot"]["official_db_sha256"] == {
              "core": "0afbb43cfc04b4d676e626015756d2f7af6dc87c418e4f00c5d622859e9396c2",
              "extra": "a24b44097c1a33ba489af1baf26b1558426cf0107edcb5832fb70df85b6ca0ad",
              "multilib": "b3084b83f29a348824fb7d66eae7be1283485bef7710042b9b4109a836fd0567"})
    paper = open(os.path.join(EST, "paper", "paper.tex"), encoding="utf-8").read()
    check("paper.tex headline numbers/baseline/sensitivity/bib",
          all(x in paper for x in ["24/240", "19/240", "503/4{,}873",
              "4{,}628/45{,}730", "433/4{,}873", "3{,}999/45{,}730",
              "AUR_submission_guidelines", "namcap"])
          and "silent rot" not in paper)
    check("establishment summary.json numbers agree",
          est_summary["main"]["F"] == 24
          and est_summary["main"]["wilson95"] == [0.0681, 0.1445]
          and est_summary["census"] == {"F": 503, "n": 4873,
              "note": "epoch-fixed corrected census; frozen strict census F503/4871"}
          and est_summary["pilot"]["F"] == 6
          and est_summary["pilot"]["replaces_sensitivity_F"] == 5
          and est_summary["main"]["replaces_sensitivity_F"] == 19)

    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s",
                        os.path.join(EST, "tests")],
                       capture_output=True, text=True, timeout=300)
    check("unit tests pass", r.returncode == 0,
          (r.stderr or r.stdout).strip().splitlines()[-1]
          if (r.stderr or r.stdout).strip() else "")

    print(f"{sum(ok for _, ok in checks)}/{len(checks)} checks pass")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
