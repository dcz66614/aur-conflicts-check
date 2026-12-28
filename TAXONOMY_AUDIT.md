# P175 taxonomy audit — main F units

Audit of the 24 main-study F units and their 33 absent Conflicts
targets (all 33 distinct), recounted from the raw frozen snapshot
by `scripts/audit_taxonomy.py` / `scripts/verify.py`. Purpose: rule
out parser/inventory artifacts before claiming the targets are
genuinely absent.

## Mechanical checks (absent entries, of 33)

- Soname-like (contains `.so`): **0**. The pre-registered
  sensitivity count (non-soname absent) is therefore also 24/240.
- Case variant of an existing name (case-insensitive match in the
  strict+loose inventory): **0**.
- Loose-provides-only (present only under a loose provides parse —
  uppercase virtuals, epoch versions, `.so` sonames — that the
  strict study regex drops; 529 such names remain loose-only epoch-fixed (534 frozen)): **0**. Expanding the inventory to loose provides
  flips 0 of the 276 sampled pilot/main units.
- Official or AUR group name (106 official + 876 AUR groups): **0**.
- PackageBase-only name (123,726 PackageBases): **0**.
- Replaces-only (named in some AUR/official package's Replaces
  list but not a package/provides name): **6 entries** —
  gajim-hg, gajim-svn, ioport, kwin-effects-forceblur,
  lxterminal-gtk3, tal-reverb3-bin — covering **5 units** whose
  absent targets are all Replaces-only (gajimbo-git, ioport-git,
  kwin-effects-better-blur-dx-patched, lxterminal-gtk2,
  tal-reverb3-vst3-bin). Replaces is not Provides: the replacing
  package does not make the replaced name installable, so a
  conflict against it cannot trigger from the inventory, but
  replaces+conflicts is usually migration semantics (r2); these
  stay F only under the frozen absence estimand. Sensitivity:
  excluding replaces-only units, main would be 19/240 (7.9%) and
  pilot 5/36 (pylote is also Replaces-only).
- Direct stem variant of the declarant (equal after stripping
  -git/-bin/-svn/-hg/-alpha/-vst3-bin/-dkms-git/-patched/-x/
  -gtk2/-gtk3 suffixes): **18/33**. The remaining **15/33** are
  non-stem names (name similarity only, not proven same project) (e.g.
  python-magic-git → python-file-magic, ir-lv2-git → lv2-ir,
  cnijfilter-mp620 → ppd-mp620-630, mse-mtg-new-levelers →
  mse-mtg-phyrexian / magicseteditor-mtg-base). No absent target
  looks like a random typo of an unrelated name; the pattern is
  deleted/renamed sibling variants.

## The 24 main F units

ip-info-git → ip-info-bin; clash-flutter-git →
clash-flutter-git-bin, clash-flutter-git-alpha,
clash-flutter-git-alpha-bin, clash-flutter-git-alpha-git;
mse-mtg-new-levelers → mse-mtg-phyrexian, magicseteditor-mtg-base;
openprinting-ppds-pxlcolor-ricoh → ppd-ricoh;
kwin-effects-better-blur-dx-patched → kwin-effects-forceblur;
gnuarmeclipse-qemu-git → gnuarmeclipse-qemu-bin;
gadget-deadbeef-legacy-dhcp → gadget-deadbeef; python-magic-git →
python-file-magic; uplexa-bin → uplexa; go-tools-git →
go-tools-complete-git, go-imports-git; zentile-bin → bin32-zentile;
ioport-git → ioport; mkgmap-splitter-svn → mkgmap-splitter;
mt7601u-dkms-git → mt7601u, mt7601u-ap-dkms, mt7601u-firmware;
gnome-shell-extension-drop-down-terminal-x →
gnome-shell-extension-drop-down-terminal,
gnome-shell-extension-drop-down-terminal-git; cnijfilter-mp620 →
ppd-mp620-630; ir-lv2-git → lv2-ir; ccti → ccti-bin;
tal-reverb3-vst3-bin → tal-reverb3-bin; lxterminal-gtk2 →
lxterminal-gtk3; toggldesktop-git → toggldesktop-bin;
manifold-cli-bin → manifold-cli; gajimbo-git → gajim-hg, gajim-svn;
evernote-for-linux-bin → evernote-for-linux.

Pilot F units show the same pattern (all sibling variants):
pylote-git → pylote, astra3dengine-git → astra3dengine-bin,
python-factoriolib → python-factoriolib-git,
silentarmy-nvmod-git → silentarmy-git, python-ddns →
newfuture-ddns-bin, whispers-cuda-bin → whispers-vulkan-git.

## Clustering

The 240 main units span 230 distinct PackageBases; the 24 F units
span 24 distinct PackageBases, so F is not a split-package cluster
artifact (descriptive base-level rate 24/230 = 10.4%).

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
