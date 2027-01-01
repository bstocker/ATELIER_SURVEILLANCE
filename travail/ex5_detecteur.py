"""Exercice 5, livrable n° 3 : détecter l'attaque par un seuil global.

Compter les SYN par adresse source (fonction compter, déjà écrite) ne suffit pas : l'attaquant change
d'adresse à chaque paquet, donc chaque adresse reste discrète. La parade : compter TOUS les SYN ensemble,
et donner l'alerte si leur nombre dépasse un seuil. C'est la fonction alerte, à vous de l'écrire.

Sur le nœud 1, pendant qu'une attaque tourne (exercice 4) :  python3 travail/ex5_detecteur.py
Copiez l'alerte dans le canal général de ce Discord, avec une capture d'écran.
"""
import json
import logging
import sys
from collections import Counter
from pathlib import Path

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import IP, TCP, sniff  # noqa: E402

DUREE = 20     # durée d'écoute, en secondes
SEUIL = 100    # au-delà de ce nombre total de SYN, on donne l'alerte


def est_syn(paquet):
    """Déjà écrit. True si le paquet est un SYN seul : un début de connexion, sans ACK."""
    return paquet.haslayer(TCP) and paquet.haslayer(IP) and paquet[TCP].flags == "S"


def compter(paquets):
    """Déjà écrit. Pour chaque adresse IP source, le nombre de paquets SYN qu'elle a envoyés."""
    compteur = Counter()
    for paquet in paquets:
        if est_syn(paquet):
            compteur[paquet[IP].src] += 1
    return compteur


def alerte(paquets, seuil=SEUIL):
    """À COMPLÉTER. Détection par seuil GLOBAL : on compte tous les SYN ensemble, sans distinguer les sources.
    Renvoie un message commençant par "ALERTE" si le total dépasse le seuil, sinon une chaîne vide "".
    """
    total = sum(1 for paquet in paquets if est_syn(paquet))   # déjà écrit : le nombre TOTAL de SYN
    # À COMPLÉTER : le test est écrit. Quand le total dépasse le seuil, il faut renvoyer un message
    #               d'alerte (remplacez le "" juste en dessous). Il doit commencer par "ALERTE" et
    #               peut dire combien de SYN ont été reçus, et que le serveur est probablement attaqué.
    if total > seuil:
        return ""   # ← remplacez ce "" par votre message, commençant par "ALERTE"
    return ""       # en dessous du seuil : rien à signaler, on renvoie une chaîne vide


if __name__ == "__main__":
    import os
    _n = os.environ.get("NOEUD")
    if _n != "1":
        raise SystemExit(
            "Ce script doit tourner sur le nœud 1 (le serveur, là où vous écoutez).\n"
            + (f"Vous êtes sur le nœud {_n}.\n" if _n else "Vous êtes dans le Codespace, pas sur un nœud.\n")
            + "Ouvrez un terminal sur le nœud 1 :  make noeud N=1\n"
            + "puis relancez :  python3 travail/ex5_detecteur.py")
    if not isinstance(alerte([], 0), str):
        sys.exit("alerte doit renvoyer une chaîne de caractères (vide quand tout va bien).")
    print(f"Écoute du trafic TCP pendant {DUREE} s...")
    paquets = sniff(filter="tcp", iface="eth0", timeout=DUREE, store=1)
    compteur = compter(paquets)
    for ip, n in compteur.most_common(10):
        print(f"  {ip} : {n} paquets SYN")
    total = sum(compteur.values())
    message = alerte(paquets)
    if message:
        print(message)
    elif total > SEUIL:
        print(f"{total} paquets SYN au total, au-dessus du seuil de {SEUIL}, mais alerte n'a rien renvoyé.")
        print("Votre fonction alerte n'est sans doute pas terminée : complétez-la, puis relancez.")
    else:
        print(f"Trafic normal : {total} paquets SYN au total.")
    rapport = Path(__file__).resolve().parent.parent / "livrables" / "detection.json"
    rapport.write_text(json.dumps({"compteur": dict(compteur), "total": total, "alerte": message}, indent=2) + "\n", encoding="utf-8")
    print("Rapport écrit dans livrables/detection.json")
