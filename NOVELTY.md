# Novelty and related work (r2)
Web search 2026-12-27 (r1) and rechecked r2: no prior measurement
of orphaned AUR Conflicts target absence found; Factorio/Moodle
dependency-absence searches were the closest analogues and neither
measures Arch Conflicts. Distinct from P146 AUR optdepends (22/240),
P174 Homebrew conflicts (0/36), P153/P165 AUR checkdepends/
optdepends, P129-132 required-dependency fields.

Related work / semantics (read 2026-12-27):
- PKGBUILD(5), https://man.archlinux.org/man/PKGBUILD.5.en.txt :
  conflicts follows depends format, versioned conflicts supported;
  provides is virtual provisions (name=version); replaces handles
  renamed/combined packages; epoch is a positive integer forcing
  newer-than comparison, so name<1:2.0 is legal syntax.
- AUR submission guidelines,
  https://wiki.archlinux.org/title/AUR_submission_guidelines :
  do not use replaces unless renamed; alternate versions use
  conflicts (+provides if required by others); replaces makes
  pacman replace an installed package on sync, conflicts is
  evaluated when installing. This is why replaces+conflicts
  against an absent old name is usually migration semantics, not
  rot, and why we report the 19/240 sensitivity.
- namcap / AUR audit tooling checks a single PKGBUILD/package for
  sanity; no registry-wide audit resolves Conflicts targets
  against the full AUR+official inventory, which is the gap this
  frozen-frame measurement fills. Claim is prevalence + checker,
  not mechanism discovery.
- Maintained baseline added r2: F 4,628/45,730 (10.1%) vs orphan
  census 503/4,873 epoch-fixed (10.3%; frozen 503/4,871); absent-name Conflicts are not
  orphan-specific.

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
