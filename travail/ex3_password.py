"""Exercice 3 : ne faire ressortir que le mot de passe.

Votre écouteur de l'exercice 2 montre toutes les requêtes. Le professeur, lui, envoie de loin en loin une
connexion qui contient « password=... ». Écrivez la fonction qui va chercher cette valeur dans un paquet.

Lancez-le sur le nœud 1, pendant que `make trafic` tourne :  python3 travail/ex3_password.py
Le mot trouvé est à copier dans le canal général de ce Discord, avec une capture d'écran.
"""
import logging

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import Raw, sniff  # noqa: E402

CHERCHE = "password"


def extraire(paquet, mot=CHERCHE):
    """Si le paquet contient « mot=valeur », renvoie la valeur. Sinon, renvoie None.

    Exemple : pour le contenu « ...utilisateur=prof&password=abricot HTTP/1.1 », extraire renvoie "abricot"."""
    if not paquet.haslayer(Raw):
        return None
    contenu = paquet[Raw].load.decode(errors="ignore")
    cle = mot + "="
    # À COMPLÉTER. Le premier cas vous est donné : si la clé n'est pas là, il n'y a rien à renvoyer.
    if cle not in contenu:
        return None
    apres = contenu.split(cle, 1)[1]   # déjà écrit : tout ce qui suit « password= »
    # À COMPLÉTER : sur « apres », coupez d'abord avant le premier « & », puis avant la première espace,
    #               et renvoyez le résultat (remplacez None).
    #   - couper avant le premier « & » se fait avec .split("&")[0]
    #   - couper avant la première espace se fait avec .split()[0]
    return None


def montrer(paquet):
    valeur = extraire(paquet)
    if valeur is not None:
        print(f"Mot de passe trouvé : {valeur}")


if __name__ == "__main__":
    import os
    _n = os.environ.get("NOEUD")
    if _n != "1":
        raise SystemExit(
            "Ce script doit tourner sur le nœud 1 (le serveur, là où vous écoutez).\n"
            + (f"Vous êtes sur le nœud {_n}.\n" if _n else "Vous êtes dans le Codespace, pas sur un nœud.\n")
            + "Ouvrez un terminal sur le nœud 1 :  make noeud N=1\n"
            + "puis relancez :  python3 travail/ex3_password.py")
    print("Recherche du mot de passe dans le trafic (Ctrl+C pour arrêter)...")
    sniff(filter="tcp port 80", iface="eth0", prn=montrer, store=0)
