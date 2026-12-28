# P175 orphaned AUR Conflicts target absent — pilot GO, main done
Protocol sha256 37f71e00… frozen before resolution (v2; v1 Factorio
abandoned pre-outcome as list API lacks dependencies).
Snapshot: AUR meta 131,732 records sha ae073f3a…; official core/extra/
multilib dbs same-day P146 snapshot (mirror download stalled, disclosed);
universe 182,063 names+provides.
Declarants (orphaned, >=1 supported Conflicts): 4,871; additional 4,835.
Pilot hash-order 36: F 6/36, N 30, U 0, conclusive 36/36, bounds
[6/36,6/36], sensitivity (non-soname) 6/36; 45 entries, 6 absent;
controls 12/12, replay 6/6. Gates all pass -> GO.
Pilot F: pylote-git->pylote, astra3dengine-git->astra3dengine-bin,
python-factoriolib->python-factoriolib-git, silentarmy-nvmod-git->
silentarmy-git, python-ddns->newfuture-ddns-bin,
whispers-cuda-bin->whispers-vulkan-git. All sibling-variant names
deleted/renamed, genuine absent, no soname/case taxonomy loss.
Main next 240 (no pooling): F 24/240 (10.0%), N 215, U 1, conclusive
239/240, bounds [24/240,25/240], sensitivity 24/240; 304 entries,
33 absent. Census 503/4,871 (10.3%) consistent.
Estimand: frozen snapshot orphaned declarants only, not AUR-wide.
Establishment/Gemini/GitHub not done (pilot task); ready for establishment.

## r2 corrections (establishment/Gemini done; REVISE addressed) (Gemini REVISE, 2026-12-27)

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
  essentially the orphan census rate 503/4,871 (10.3%). Orphanhood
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
  (6/36, 24/240), universe 182,063->182,068, census N
  4,360->4,362, entries 6,180->6,182, loose-only provides
  534->529. CLI and verify.py now parse epochs and assert the
  snapshot/protocol SHA-256 hashes.
