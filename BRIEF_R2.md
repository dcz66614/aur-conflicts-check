# P175 Final Review Brief r2 (Gemini Neon High, parent sends)

r1 verdict REVISE. This r2 addresses every r1 point; please verify
independently, think independently, do not agree by default, use
live browsing with URL + read date or mark unverified. End with
exactly one line: FINAL_VERDICT: PASS / REVISE / FAIL.

Study: orphaned AUR Conflicts target absent from AUR names/provides
+ official core/extra/multilib names/provides, frozen 2026-12-27.
Pilot F6/36, main F24/240 (10.0%, Wilson 6.81%-14.45% model-based
reordering, frozen frame), census F503/4,871 frozen (10.3%; epoch-fixed 503/4,873).

r2 changes to check:
1. Mechanism corrected: absent != never triggers. It cannot
   trigger from the inventory, but fires vs locally installed old
   packages / pacman -U, and if the name returns. Limitations
   inverted sentence fixed.
2. Maintained baseline added: F 4,628/45,730 (10.1%) vs orphan
   10.3%; no orphan-specific excess claimed.
3. Replaces-only conceded as usually rename/migration semantics
   (ioport-git etc. replace+conflict own old name; official
   lxterminal replaces+conflicts lxterminal-gtk3). Conservative
   sensitivity main 19/240, pilot 5/36.
4. Taxonomy: related-other renamed non-stem 15/33 (similarity
   only); added own Depends/OptDepends/Provides 0/33, Replaces
   3/33; soname/case/loose/group/PackageBase all 0/33.
5. Epoch legal syntax fixed in CLI+verify (name<1:2.0): pilot/main
   unchanged, universe 182,068, census N4,362 entries6,182,
   loose-only 529. Docstring contradiction removed.
6. verify.py now asserts snapshot/protocol SHA-256 hashes,
   maintained baseline, taxonomy extras; RESULTS.md updated.
7. Novelty/related work expanded (PKGBUILD(5), AUR guidelines
   replaces-vs-conflicts, namcap scope).

Files: BRIEF.md, RESULTS.md, PILOT_PROTOCOL.md, NOVELTY.md,
TAXONOMY_AUDIT.md, summary.json, paper.tex, aur_conflicts_check.py,
test_cli.py, verify.py.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
