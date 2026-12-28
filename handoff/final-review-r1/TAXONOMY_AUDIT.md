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
  strict study regex drops; 534 such names exist in the snapshot
  inventory): **0**. Expanding the inventory to loose provides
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
  conflict against it still never triggers and these stay F under
  the estimand. Sensitivity: if Replaces were (incorrectly, in our
  view) counted as a provider, main would be 19/240 (7.9%) and
  pilot 5/36 (pylote is also Replaces-only).
- Direct stem variant of the declarant (equal after stripping
  -git/-bin/-svn/-hg/-alpha/-vst3-bin/-dkms-git/-patched/-x/
  -gtk2/-gtk3 suffixes): **18/33**. The remaining **15/33** are
  related same-project names with a different stem (e.g.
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
