#!/usr/bin/env python3
"""Le trafic des visiteurs du site, et le professeur qui s'y connecte.

Lancé par `make trafic`, depuis le nœud 3. Il envoie sans arrêt des requêtes HTTP au serveur Web du
nœud 1 (10.0.45.4). La plupart sont des visites ordinaires ; de temps en temps, une connexion contient
un mot de passe. C'est ce mot que vous devez retrouver en écoutant le trafic.

Le tout est en clair : voilà pourquoi on peut le lire au passage."""
from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from secret import compte_github, motdepasse  # noqa: E402

SERVEUR, PORT = "10.0.45.4", 80
ORDINAIRE = ["/", "/produits", "/produits?categorie=plantes", "/panier", "/panier?article=rosier",
             "/contact", "/aide", "/connexion?utilisateur=visiteur"]


def requete(chemin: str) -> None:
    """Ouvre une connexion, envoie une requête HTTP GET, lit la réponse et raccroche."""
    try:
        with socket.create_connection((SERVEUR, PORT), timeout=3) as s:
            s.sendall(f"GET {chemin} HTTP/1.1\r\nHost: tilvert.local\r\nConnection: close\r\n\r\n".encode())
            s.recv(1024)
    except OSError:
        pass  # le serveur n'est peut-être pas encore monté : on réessaiera au tour suivant


def main() -> int:
    mot = motdepasse(compte_github())
    connexion_prof = f"/connexion?utilisateur=prof&password={mot}"
    print(f"Trafic en cours vers http://{SERVEUR}/ (Ctrl+C pour arrêter).")
    tour = 0
    while True:
        requete(ORDINAIRE[tour % len(ORDINAIRE)])
        if tour % 7 == 3:                 # une connexion du professeur de loin en loin, noyée dans le reste
            requete(connexion_prof)
        tour += 1
        time.sleep(1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
