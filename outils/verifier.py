#!/usr/bin/env python3
"""Vérification de l'atelier. Lit vos fichiers, ne les modifie jamais.

    python3 outils/verifier.py          où j'en suis
    python3 outils/verifier.py 2        le détail de l'exercice 2
    python3 outils/verifier.py --ci     pour GitHub Actions : échec si un exercice commencé est faux
"""
from __future__ import annotations

import subprocess
import sys

from contexte import FIN, GRAS, GRIS, RACINE, ROUGE, TRAVAIL, VERT, FichierIllisible
from exercices import EXERCICES


class Resultat:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.infos: list[str] = []

    def err(self, t: str) -> None:
        self.erreurs.append(t)

    def info(self, t: str) -> None:
        self.infos.append(t)

    def verifie(self, condition, message: str) -> None:
        if not condition:
            self.err(message)

    @property
    def ok(self) -> bool:
        return not self.erreurs


def lancer(n) -> Resultat:
    r = Resultat()
    try:
        EXERCICES[n][2](r)
    except FichierIllisible as e:
        r.erreurs = [str(e)]
    return r


def depart(n) -> str | None:
    """Le fichier tel qu'il était à la création du dépôt (premier commit)."""
    def git(*a: str) -> str | None:
        try:
            p = subprocess.run(["git", "-C", str(RACINE), *a], capture_output=True, text=True, encoding="utf-8", timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return p.stdout if p.returncode == 0 else None
    premier = (git("rev-list", "--max-parents=0", "HEAD") or "").split()
    return git("show", f"{premier[-1]}:./travail/{EXERCICES[n][0]}") if premier else None


def commence(n) -> bool:
    f = TRAVAIL / EXERCICES[n][0]
    return f.exists() and f.read_text(encoding="utf-8") != depart(n)


def cle(texte: str):
    """« 2 » devient l'exercice 2, « a » le parcours A. None si l'exercice n'existe pas."""
    t = texte.strip().upper()
    n = int(t) if t.isdigit() else t
    return n if n in EXERCICES else None


def possibles() -> str:
    return ", ".join(str(k) for k in EXERCICES)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg and arg != "--ci":
        n = cle(arg)
        if n is None:
            print(f"Exercices possibles : {possibles()}")
            return 1
        r = lancer(n)
        print(f"\n{GRAS}Exercice {n} : {EXERCICES[n][1]}{FIN}\n")
        for e in r.erreurs:
            print(f"  {ROUGE}✗{FIN} {e}")
        if r.ok:
            print(f"  {VERT}✓ Réussi.{FIN} " + " ".join(r.infos))
        return 0 if r.ok else 1
    echecs = 0
    print()
    for n, (_, nom, _) in EXERCICES.items():
        if not commence(n):
            print(f"  {GRIS}○ {n}  {nom} : pas commencé{FIN}")
            continue
        r = lancer(n)
        if r.ok:
            print(f"  {VERT}✓{FIN} {n}  {nom}")
        else:
            echecs += 1
            print(f"  {ROUGE}✗{FIN} {n}  {nom} : {len(r.erreurs)} point(s) à revoir, tapez make check EX={n}")
    print()
    return 1 if arg == "--ci" and echecs else 0


if __name__ == "__main__":
    sys.exit(main())
