"""Parcours expert A : bien choisir le seuil.

Un seuil trop bas donne l'alerte pour un simple pic de visites ; trop haut, il laisse passer l'attaque.
Une capture d'une vraie attaque est dans donnees/capture_syn.pcap. Mesurez-la, puis proposez un seuil.

Dans le terminal du Codespace :  python3 travail/exA_proteger.py
"""
import logging
from pathlib import Path

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import IP, TCP, rdpcap  # noqa: E402

CAPTURE = Path(__file__).resolve().parent.parent / "donnees" / "capture_syn.pcap"


def est_syn(paquet):
    """Déjà écrit. True si le paquet est un SYN seul."""
    return paquet.haslayer(TCP) and paquet.haslayer(IP) and paquet[TCP].flags == "S"


def sources_syn(paquets):
    """À COMPLÉTER. Renvoie l'ensemble (set) des adresses IP source qui ont envoyé au moins un SYN."""
    sources = set()   # déjà écrit : l'ensemble, vide au départ
    # À COMPLÉTER : parcourez les paquets ; pour chacun qui est un SYN (est_syn le dit),
    #               ajoutez son adresse source à l'ensemble « sources ».
    #   - ajouter une valeur à un ensemble se fait avec sources.add(...)
    #   - l'adresse source d'un paquet s'écrit paquet[IP].src
    return sources


# Combien d'adresses différentes attaquent ? (lisez le nombre affiché par le script)
NOMBRE_SOURCES = 0
# Un seuil global qui déclenche sur cette attaque, mais laisserait passer une dizaine de vrais visiteurs.
SEUIL_CHOISI = 0


if __name__ == "__main__":
    paquets = rdpcap(str(CAPTURE))
    total = sum(1 for p in paquets if est_syn(p))
    sources = sources_syn(paquets)
    print(f"{total} paquets SYN, venant de {len(sources)} adresse(s) différente(s).")
    print(f"Votre seuil : {SEUIL_CHOISI}")
