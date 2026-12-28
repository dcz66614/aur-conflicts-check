# P175 Final Review Brief (for Gemini Neon High, parent serializes sending)

Study: orphaned AUR packages whose declared `Conflicts` target is
absent from AUR names/provides + official core/extra/multilib
names/provides, frozen 2026-12-27 snapshot. Estimand: orphaned
declarants in that snapshot only, not AUR-wide prevalence.

Please review the attached flat files independently for correctness
of the estimand, gates, numbers, disclosures, taxonomy audit and
claims. Think independently; do not agree with the authors by
default. Use live browsing to verify external facts (AUR/PKGBUILD
conflicts semantics, pacman conflict triggering, orphan definition,
Provides vs Replaces semantics), with URL + read date for each, or
mark unverified. Reply with findings by severity and end with
exactly one line:
FINAL_VERDICT: PASS
or FINAL_VERDICT: REVISE
or FINAL_VERDICT: FAIL

Headline claims to check:
- Snapshot: AUR 131,732 records; official core/extra/multilib dbs
  reused from the same-day P146 snapshot (mirror download stalled,
  disclosed); universe 182,063 names+provides; orphaned declarants
  4,871, additional pool 4,835. Protocol frozen before resolution
  (v2; v1 Factorio abandoned pre-outcome).
- Pilot hash-order 1–36: F 6/36, N 30, U 0, conclusive 36/36,
  bounds [6/36, 6/36], sensitivity (non-soname) 6/36, 45 entries,
  6 absent, controls 12/12, replay 6/6 → GO.
- Main hash-order 37–276, no pooling: F 24/240 (10.0%), N 215,
  U 1, conclusive 239/240, bounds [24/240, 25/240], Wilson 95%
  6.81%–14.45% labelled model-based reordering uncertainty over
  the frozen frame only, sensitivity 24/240, 304 entries, 33 absent.
- Census descriptive (same snapshot, includes pilot+main):
  503/4,871 (10.3%), N 4,360, U 8.
- Taxonomy audit of 24 main F / 33 absent: soname 0, case-variant
  0, loose-provides-only 0, group 0, PackageBase-only 0;
  stem-variant 18/33, related same-project 15/33; Replaces-only
  6 entries / 5 units — authors keep them F (Replaces ≠ Provides)
  and report sensitivity main 19/240, pilot 5/36 if counted.
  Challenge this judgement specifically.
- Disclosures: presence only (version constraints unassessed);
  unofficial-repo-only names count absent; single-day snapshot;
  official dbs reused same-day; no separate main-protocol document
  and pilot script computed all declarant classes in memory during
  selection (only pilot outcomes printed/persisted then), so main
  was not blind in the strong sense; mechanism known anecdotally,
  contribution is frozen-frame prevalence + checker; distinct from
  P146 optdepends and P174 Homebrew conflicts 0/36.
- Artifact: aur-conflicts-check, supplied snapshot only (aur-meta
  json.gz + official dbs or names file), single-package + orphan
  aggregate, fail-closed, --timeout explicit but never consumed
  (no network), 13 unit tests, verify.py recounts pilot/main/
  census/taxonomy from raw and asserts all numbers.
- Paper PDF is a plain matplotlib render (no pdflatex in the build
  environment, disclosed in the paper); paper.tex is attached.
  Flag if that blocks PASS.

Files attached: BRIEF.md, RESULTS.md, PILOT_PROTOCOL.md,
NOVELTY.md, TAXONOMY_AUDIT.md, summary.json, paper.tex,
aur_conflicts_check.py, test_cli.py, verify.py.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
