# P175 pilot protocol (frozen before target resolution, v2)
Note: v1 Factorio abandoned before any outcome (list API lacks dependencies).
Mechanism: orphaned AUR package Conflicts entry target absent from AUR
names/provides + official core/extra/multilib names/provides. Pacman never
triggers the conflict; listing stays green. Distinct from P146 optdepends,
P174 Homebrew conflicts, P129-132/153/165 AUR deps/optdepends/checkdepends.
Frame: fresh AUR packages-meta-ext-v1 + official dbs snapshot.
Declarant: Maintainer null, >=1 supported Conflicts entry (name regex
^[a-z0-9][a-z0-9@._+-]*(op version)?$), target != self.
Pilot hash-order sha256("p175:"+name) first 36.
F >=1 absent; N all present; U unsupported-only/no supported excluded,
unsupported alongside -> U if no F.
Sensitivity F: absent entry not soname-like (no .so) .
Gates F>=3, sensitivity>=3, conclusive>=33, additional>=240, controls 12/12, replay 6/6.
