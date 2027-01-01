"""Le mot de passe « envoyé par le professeur » à chaque étudiant.

Il est calculé à partir du compte GitHub du dépôt : chaque étudiant reçoit un mot différent, et le
formateur retrouve le mot attendu avec suivi_depots.py, sans rien distribuer avant la séance.

Ce mot ne sert qu'à produire un trafic réaliste (outils/trafic.py) et à aider le formateur. Il n'entre
jamais dans la note : make check juge le CODE de l'étudiant, avec de faux paquets, pas ce mot."""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

SEL = "securite-python-seance3"
MOTS = [m.strip() for m in (Path(__file__).resolve().parent.parent / "donnees" / "mots.txt")
        .read_text(encoding="utf-8").splitlines() if m.strip() and not m.startswith("#")]


def motdepasse(compte: str) -> str:
    """Le mot attendu pour un compte GitHub donné. Toujours le même pour un même compte."""
    graine = hashlib.sha256((compte.strip().lower() + SEL).encode("utf-8")).hexdigest()
    return MOTS[int(graine, 16) % len(MOTS)]


def compte_github(racine: Path | None = None) -> str:
    """Le compte GitHub du dépôt, lu dans git remote. « demo » si le dépôt n'a pas d'origine (copie locale)."""
    racine = racine or Path(__file__).resolve().parent.parent
    try:
        url = subprocess.run(["git", "-C", str(racine), "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        url = ""
    import re
    m = re.search(r"github\.com[:/]([\w.-]+)/", url)
    return m[1].lower() if m else "demo"


if __name__ == "__main__":
    print(motdepasse(compte_github()))
