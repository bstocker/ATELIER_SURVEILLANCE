"""Exercice 2 : ne garder que les requêtes HTTP.

L'écouteur de l'exercice 1 affichait tout. Ici, vous écrivez la règle qui reconnaît une requête HTTP :
un paquet qui porte des données (couche Raw), transportées par TCP, à destination du port 80.

Lancez-le sur le nœud 1, pendant que `make trafic` tourne :  python3 travail/ex2_http.py
"""
import logging

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import Raw, TCP, sniff  # noqa: E402


def est_http(paquet):
    """Renvoie True si le paquet est une requête HTTP (données en clair vers le port 80), sinon False."""
    # La réponse réunit trois conditions, reliées par « and ». La première est écrite ci-dessous.
    # À COMPLÉTER : ajoutez les deux autres sur le même modèle, à la suite du « and ».
    #   1. le paquet porte des données          (déjà écrit)
    #   2. ces données voyagent en TCP          (à ajouter)
    #   3. le port de destination vaut 80       (à ajouter : le port de destination s'écrit paquet[TCP].dport)
    return paquet.haslayer(Raw)


def montrer(paquet):
    if est_http(paquet):
        print(paquet[Raw].load.decode(errors="ignore").splitlines()[0])


if __name__ == "__main__":
    import os
    _n = os.environ.get("NOEUD")
    if _n != "1":
        raise SystemExit(
            "Ce script doit tourner sur le nœud 1 (le serveur, là où vous écoutez).\n"
            + (f"Vous êtes sur le nœud {_n}.\n" if _n else "Vous êtes dans le Codespace, pas sur un nœud.\n")
            + "Ouvrez un terminal sur le nœud 1 :  make noeud N=1\n"
            + "puis relancez :  python3 travail/ex2_http.py")
    print("Requêtes HTTP vers le port 80 (Ctrl+C pour arrêter)...")
    sniff(filter="tcp port 80", iface="eth0", prn=montrer, store=0)
