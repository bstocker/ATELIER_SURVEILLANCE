#!/usr/bin/env python3
"""make livrable : vérifie l'exercice 5, puis écrit livrables/bilan.md à partir de votre dernière détection."""
from __future__ import annotations

import json
import sys

import verifier
from contexte import LIVRABLES
from exercices import EXERCICES


def main() -> int:
    if not verifier.lancer(5).ok:
        print("L'exercice 5 n'est pas terminé. Tapez make check EX=5, ou make rattrapage EX=5")
        return 1
    rapport = LIVRABLES / "detection.json"
    if not rapport.exists():
        print("Il manque le rapport du détecteur. Sur le nœud 1, lancez : python3 travail/ex5_detecteur.py")
        return 1
    d = json.loads(rapport.read_text(encoding="utf-8"))
    compteur = sorted(d.get("compteur", {}).items(), key=lambda kv: kv[1], reverse=True)
    lignes_syn = [f"| {ip} | {n} |" for ip, n in compteur[:10]] or ["| (aucune) | 0 |"]
    verdict = d.get("alerte") or f"Trafic normal : {d.get('total', 0)} paquets SYN au total."
    etats = [f"| {n} | {EXERCICES[n][1]} | {'réussi' if verifier.lancer(n).ok else 'à finir'} |" for n in EXERCICES]
    bilan = LIVRABLES / "bilan.md"
    bilan.unlink(missing_ok=True)
    bilan.write_text("\n".join([
        "# Bilan de la séance 3", "",
        "Livrable n° 3 : `travail/ex5_detecteur.py`, le détecteur d'attaque par seuil global.", "",
        "| N° | Exercice | État |", "|---|---|---|", *etats, "",
        "## La dernière écoute", "",
        f"Total de paquets SYN : **{d.get('total', 0)}**", "",
        "| Adresse source | Paquets SYN |", "|---|---|", *lignes_syn, "",
        "## Verdict", "", verdict]) + "\n", encoding="utf-8")
    print("Bilan écrit dans livrables/bilan.md. Pensez à envoyer votre travail sur GitHub.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
