#!/usr/bin/env python3
"""Un écouteur tout prêt, pour l'exercice 1. Il affiche le contenu de chaque paquet HTTP qui passe.

    python3 outils/ecouter.py        (sur le nœud 1, pendant que make trafic tourne)

Arrêtez-le avec Ctrl+C. Vous écrirez vous-même votre écouteur aux exercices 2 et 3."""
import logging

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import Raw, sniff  # noqa: E402


def montrer(paquet):
    if paquet.haslayer(Raw):
        contenu = paquet[Raw].load.decode(errors="ignore").splitlines()
        if contenu:
            print(contenu[0])   # la première ligne de la requête, par exemple : GET /produits HTTP/1.1


if __name__ == "__main__":
    import os
    _n = os.environ.get("NOEUD")
    if _n != "1":
        raise SystemExit(
            "Ce script doit tourner sur le nœud 1 (le serveur, là où vous écoutez).\n"
            + (f"Vous êtes sur le nœud {_n}.\n" if _n else "Vous êtes dans le Codespace, pas sur un nœud.\n")
            + "Ouvrez un terminal sur le nœud 1 :  make noeud N=1\n"
            + "puis relancez :  python3 outils/ecouter.py")
    print("À l'écoute du trafic sur le port 80 (Ctrl+C pour arrêter)...")
    sniff(filter="tcp port 80", iface="eth0", prn=montrer, store=0)
