#!/usr/bin/env python3
"""make tester : pour le formateur, avant de publier. Rejoue l'atelier dans une copie temporaire et contrôle que :
  - un dépôt neuf affiche tous les exercices « pas commencé », et GitHub Actions passe ;
  - aucun fichier de départ n'est déjà juste ;
  - toutes les solutions de rattrapage sont justes, et le livrable se produit ;
  - make zero remet le fichier de départ, et un fichier mal écrit donne un message clair."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from contexte import RACINE
from exercices import EXERCICES

ratés = 0


def controle(ok: bool, quoi: str) -> None:
    global ratés
    ratés += not ok
    print(("  ✓ " if ok else "  ✗ ") + quoi)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "atelier"
        shutil.copytree(RACINE, d, ignore=shutil.ignore_patterns(".git", "__pycache__", ".sauvegarde"))
        for f in [*(d / "livrables").glob("*.md"), *(d / "livrables").glob("*.json")]:
            f.unlink()

        def py(*a: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, *a], cwd=d, capture_output=True, text=True, encoding="utf-8")

        for c in (["init", "-q"], ["add", "."], ["-c", "user.name=test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false", "commit", "-qm", "depart"]):
            subprocess.run(["git", *c], cwd=d, check=True)
        p = py("outils/verifier.py", "--ci")
        controle(p.returncode == 0 and p.stdout.count("pas commencé") == len(EXERCICES), "dépôt neuf : rien de commencé, GitHub Actions passe")
        for n, (nom, _, _) in EXERCICES.items():
            f = d / "travail" / nom
            debut = f.read_text(encoding="utf-8")
            controle(py("outils/verifier.py", str(n)).returncode == 1, f"exercice {n} : le fichier de départ n'est pas déjà juste")
            f.write_text("a: [1\nb: : 2\n", encoding="utf-8")
            p = py("outils/verifier.py", str(n))
            controle("n'est pas lisible" in p.stdout and not p.stderr, f"exercice {n} : un fichier mal écrit donne un message clair")
            py("outils/rattrapage.py", "zero", str(n))
            controle(f.read_text(encoding="utf-8") == debut, f"exercice {n} : make zero")
            py("outils/rattrapage.py", "rattrapage", str(n))
            controle(py("outils/verifier.py", str(n)).returncode == 0, f"exercice {n} : la solution de rattrapage est juste")
        controle(py("outils/verifier.py", "--ci").returncode == 0, "atelier terminé : GitHub Actions passe")
        controle(py("outils/livrable.py").returncode == 1, "le livrable attend le rapport du détecteur")
        (d / "livrables" / "detection.json").write_text('{"compteur": {"1.2.3.4": 5}, "total": 5, "alerte": ""}', encoding="utf-8")
        controle(py("outils/livrable.py").returncode == 0 and any((d / "livrables").glob("*.md")), "le livrable est produit")
    print("\nTout est bon." if not ratés else f"\n{ratés} contrôle(s) en échec.")
    return 1 if ratés else 0


if __name__ == "__main__":
    sys.exit(main())
