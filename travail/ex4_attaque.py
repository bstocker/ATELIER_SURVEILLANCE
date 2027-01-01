"""Exercice 4 : simuler une attaque par inondation de SYN.

> ⚠️ À lancer UNIQUEMENT dans ce laboratoire isolé, contre votre propre serveur (nœud 1).
> Viser une machine réelle sans autorisation est une infraction.

Le principe : ouvrir des milliers de connexions à moitié, avec à chaque fois une fausse adresse source,
pour saturer le serveur. Vous écrivez le paquet ; la boucle qui l'envoie vous est donnée.

Lancez-le depuis le nœud 2 :  python3 travail/ex4_attaque.py
Pendant ce temps, observez sur le nœud 1 avec tcpdump (voir le README).
"""
import logging

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import IP, RandIP, TCP, send  # noqa: E402

CIBLE = "10.0.45.4"   # le serveur Web, sur le nœud 1
NOMBRE = 300          # nombre de paquets envoyés


def fabriquer():
    """Un paquet TCP SYN, avec une adresse IP source tirée au hasard, vers le port 80 de la cible.

    Empilez deux couches avec « / » :
      - IP, avec src = RandIP() (adresse au hasard) et dst = CIBLE
      - TCP, avec dport = 80 et flags = "S" (le drapeau SYN)
    """
    # À COMPLÉTER : remplacez None par le paquet décrit ci-dessus.
    return None


if __name__ == "__main__":
    import os
    _n = os.environ.get("NOEUD")
    if _n != "2":
        raise SystemExit(
            "Ce script doit tourner sur le nœud 2 (l'attaquant).\n"
            + (f"Vous êtes sur le nœud {_n}.\n" if _n else "Vous êtes dans le Codespace, pas sur un nœud.\n")
            + "Ouvrez un terminal sur le nœud 2 :  make noeud N=2\n"
            + "puis relancez :  python3 travail/ex4_attaque.py")
    print(f"Envoi de {NOMBRE} paquets SYN vers {CIBLE}:80 (laboratoire isolé).")
    for _ in range(NOMBRE):
        send(fabriquer(), verbose=0)
    print("Attaque simulée terminée.")
