# aur-conflicts-check

Check whether AUR `Conflicts` targets exist anywhere, using supplied
snapshot files only (no network): the AUR extended metadata gzip plus
official core/extra/multilib `.db` files and/or plain official-names
files. A target resolves if it is an AUR package name, an AUR
provides name, an official package name, or an official provides
name. Version constraints are parsed but not assessed (presence
only). Missing or corrupt inputs fail closed with exit code 2;
refusing to judge absence without an official inventory is also
exit 2. `--timeout` is accepted and validated but never consumed:
supplied-file mode performs no network I/O.

## Usage

Single package:

    python3 src/aur_conflicts_check.py \
      --aur-meta packages-meta-ext-v1.json.gz \
      --official-db core.db --official-db extra.db \
      --official-db multilib.db \
      --package pylote-git

Aggregate over orphaned declarants (Maintainer null):

    python3 src/aur_conflicts_check.py \
      --aur-meta packages-meta-ext-v1.json.gz \
      --official-db core.db --official-db extra.db \
      --official-db multilib.db \
      --orphans

Official names may instead (or also) come from plain files, one name
per line (`#` comments allowed): `--official-names names.txt`.

Output is JSON. Class F = at least one supported Conflicts target
absent from the whole inventory; N = all present, no unsupported
entries; U = none absent but unsupported entries alongside supported
ones; NOT_DECLARANT = no supported Conflicts entries (self-conflicts
excluded). Unsupported entries are counted, not guessed.
`--loose-provides` additionally includes loosely parsed provides
names (uppercase/epoch/.so) in the inventory; default strict mode
reproduces the P175 study classifier exactly. `%REPLACES%` is not
treated as a provider.

## Study

P175 measured orphaned AUR Conflicts declarants in a frozen
2026-12-27 snapshot: pilot F 6/36, main F 24/240 (10.0%, Wilson 95%
6.81%–14.45% as model-based reordering uncertainty over the frozen
frame), census 503/4,873 epoch-fixed (10.3%, descriptive; frozen 503/4,871), maintained baseline 4,628/45,730 (10.1%), migration-adjusted main 19/240 (7.9%). The estimand is
orphaned declarants in that snapshot only, not AUR-wide prevalence.
See RESULTS_SUMMARY.md, TAXONOMY_AUDIT.md and paper/paper.tex.
A name available only in an unofficial repository counts as absent.
Tests: `python3 -m unittest discover -s tests`.
Recount from raw: `python3 scripts/verify.py`.

## r2 corrections (Gemini REVISE, 2026-12-27)

- Mechanism wording corrected: an absent target does not make a
  conflict "never trigger" in absolute terms. It cannot trigger
  against a package installed from the frozen AUR/official
  inventory, but it still fires against a locally installed old
  package (e.g. built earlier or via `pacman -U`), and if the name
  returns it fires again. The finding is a stale/absent-name
  declaration with no current inventory counterpart, not a broken
  guard that would let a returning clash through.
- Maintained baseline (same snapshot, epoch-fixed classifier):
  maintained declarants F 4,628/45,730 (10.1%), N 41,023, U 79 —
  essentially the orphan census rate 503/4,873 epoch-fixed (10.3%; frozen 503/4,871). Orphanhood
  is therefore not shown to be the driver; absent-name Conflicts
  are about as common among maintained packages, consistent with
  deliberate migration declarations (below) plus ordinary staleness
  nobody audits. The orphan frame remains the estimand, but no
  orphan-specific excess is claimed.
- Replaces-only targets are usually migration semantics, not rot:
  ioport-git, kwin-effects-better-blur-dx-patched and
  tal-reverb3-vst3-bin themselves replace+conflict the absent old
  name; official lxterminal replaces+conflicts lxterminal-gtk3;
  gajim-hg/gajim-svn are replaced by gajim-1.3/gajim-git. Counting
  such units as not-rot gives main 19/240 (7.9%), pilot 5/36.
  Headline F keeps the frozen absence definition; the
  migration-adjusted sensitivity is the more conservative
  "genuine staleness" figure.
- Taxonomy: "related same-project" renamed non-stem (15/33); name
  similarity alone does not prove same project. Added dimensions:
  absent target in declarant's own Depends 0/33, OptDepends 0/33,
  Provides 0/33, Replaces 3/33.
- Epoch versions are legal (`name<1:2.0`); the frozen regex
  rejected the colon. Epoch-fixed recount: pilot/main unchanged
  (6/36, 24/240), universe 182,063->182,068, census declarants 4,871->4,873, N
  4,360->4,362, entries 6,180->6,182, loose-only provides
  534->529. CLI and verify.py now parse epochs and assert the
  snapshot/protocol SHA-256 hashes.

## r3 corrections (Gemini r2 REVISE, 2026-12-27)

- Canonical census is epoch-fixed: F 503, N 4,362, U 8, n 4,873
  (sum checks); frozen strict census F 503, N 4,360, U 8, n 4,871.
  Earlier mixed-denominator wording is superseded.
- Maintained baseline F 4,628/45,730 (10.1%) is in the headline;
  no orphan-specific excess or unqualified 'silent rot' claim.
- Migration-adjusted replaces-only sensitivities: pilot 5/36,
  main 19/240 (7.9%), orphan census 433/4,873 (8.9%, 70 flips),
  maintained 3,999/45,730 (8.7%, 629 flips).
- Loose/group/PackageBase expansion flips 0 of 276 sampled units.
- Official .db SHA-256 hashes are recorded in summary.json and
  asserted by verify.py, together with census/baseline/taxonomy/
  paper-number checks.
