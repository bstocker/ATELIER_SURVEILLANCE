#!/usr/bin/env python3
"""make rattrapage EX=2 : charge la solution des exercices 1 à 2 non réussis.
make zero EX=2 : remet le fichier de l'exercice 2 dans son état de départ.
Votre version est toujours gardée dans travail/.sauvegarde/."""
from __future__ import annotations

import shutil
import sys

import verifier
from contexte import RATTRAPAGE, TRAVAIL
from exercices import EXERCICES


def sauver(nom: str) -> None:
    if (TRAVAIL / nom).exists():
        (TRAVAIL / ".sauvegarde").mkdir(exist_ok=True)
        shutil.copyfile(TRAVAIL / nom, TRAVAIL / ".sauvegarde" / nom)


def main() -> int:
    action, n = sys.argv[1], verifier.cle(sys.argv[2] if len(sys.argv) > 2 else "")
    if n is None:
        print(f"Précisez l'exercice, par exemple : make {action} EX=1. Exercices possibles : {verifier.possibles()}")
        return 1
    if action == "zero":
        texte, nom = verifier.depart(n), EXERCICES[n][0]
        if texte is None:
            print("Impossible de retrouver le fichier de départ : ce dossier n'est pas un dépôt git.")
            return 1
        sauver(nom)
        (TRAVAIL / nom).write_text(texte, encoding="utf-8")
        print(f"  ↺ {nom} : état de départ (votre version est dans travail/.sauvegarde/)")
        return 0
    a_charger = [n] if isinstance(n, str) else [k for k in EXERCICES if isinstance(k, int) and k <= n]
    a_charger = [k for k in a_charger if not verifier.lancer(k).ok]
    for k in a_charger:
        nom = EXERCICES[k][0]
        sauver(nom)
        shutil.copyfile(RATTRAPAGE / nom, TRAVAIL / nom)
        print(f"  ↺ {nom} : solution chargée (votre version est dans travail/.sauvegarde/)")
    if not a_charger:
        print("Rien à charger : c'est déjà réussi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
