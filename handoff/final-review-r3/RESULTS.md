# P175 Results Summary

Orphaned AUR packages whose declared `Conflicts` target is absent
from AUR names/provides + official core/extra/multilib
names/provides, frozen 2026-12-27 snapshot. Pacman only triggers a
conflict against an installed package, so a conflict against a name
that exists nowhere in the inventory cannot trigger against an
inventory-installed package (it can still fire against a locally
installed old package), and the listing stays green.
Estimand: orphaned declarants in the frozen snapshot only — not
AUR-wide, not prevalence over time.

Snapshot: AUR metadata 131,732 records (SHA-256 ae073f3a…);
official core/extra/multilib databases are the same-day P146
snapshot reused because the mirror download stalled (disclosed;
hashes identical to P146: core 0afbb43c…, extra a24b4409…,
multilib b3084b83…). Resolution universe 182,063 frozen / 182,068 epoch-fixed names+provides.
Orphaned declarants (Maintainer null, ≥1 supported Conflicts entry,
self-conflicts excluded): 4,871 frozen / 4,873 epoch-fixed; additional pool after pilot 4,835.
Protocol frozen before target resolution (SHA-256 37f71e00…, v2;
v1 Factorio abandoned pre-outcome because its list API lacks
dependencies).

- Pilot (hash-order 1–36): F 6/36, N 30, U 0, conclusive 36/36,
  bounds [6/36, 6/36], sensitivity (non-soname absent) 6/36;
  45 supported entries, 6 absent; controls 12/12, replay 6/6.
  All gates pass → GO.
- Main (hash-order 37–276, no pooling): **F 24/240 (10.0%)**,
  N 215, U 1, conclusive 239/240, bounds [24/240, 25/240],
  Wilson 95% 6.81%–14.45% (model-based reordering uncertainty over
  the frozen frame only), sensitivity 24/240; 304 supported
  entries, 33 absent (all distinct). The single U is
  xf86-video-rendition (supported xorg-server<1.19 present; two
  unsupported X-ABI-VIDEODRV_VERSION entries).
- Census over the same snapshot (descriptive, includes pilot and
  main, not independent evidence): epoch-fixed F 503/4,873 (10.3%), N 4,362,
  U 8, bounds [503/4,873, 511/4,873], sensitivity 503;
  6,182 supported entries, 630 absent (frozen: 503/4,871, N 4,360,
  6,180 entries). Maintained baseline 4,628/45,730 (10.1%).

Taxonomy audit of the 24 main F units / 33 absent targets: soname
0, case-variant 0, loose-provides-only 0, group name 0,
PackageBase-only 0; 18/33 are direct stem variants of the declarant
(-git/-bin/-svn/-hg/toolkit/format variants), 15/33 non-stem names. Six absent entries (5 units) appear in some
package's Replaces list; Replaces is not Provides, so they remain
absent under the estimand, but counting Replaces as a provider
would give main 19/240 (7.9%) and pilot 5/36. See
TAXONOMY_AUDIT.md. Main units span 230 distinct PackageBases, the
24 F units 24 distinct (base-level 24/230, descriptive).

Limitations: presence only, version constraints unassessed;
unofficial-repo-only names count absent; single-day snapshot;
official databases reused from the same-day P146 snapshot; no
separate main-protocol document — the main study reused the frozen
pilot classifier/snapshot on the next 240 hash-order declarants,
and the pilot script computed all declarant classes in memory
during selection (only pilot outcomes printed/persisted at that
stage), so main outcomes were not blind in the strong sense;
mechanism known anecdotally, contribution is frozen-frame
prevalence + checker. Distinct from P146 optdepends, P174 Homebrew
conflicts (0/36), P129–132/153/165 AUR dependency fields.

Artifact: aur-conflicts-check, supplied snapshot only,
single-package + orphan aggregate, fail-closed, 13 unit tests.
`scripts/verify.py` recounts pilot/main/census and the taxonomy
audit from the raw snapshot and asserts every number above.
Paper PDF is a plain matplotlib render of paper.tex (no pdflatex
in this environment), disclosed in the paper.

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
