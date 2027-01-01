"""La liste des exercices de la séance 3 et ce que `make check` contrôle.

Un message d'erreur dit où regarder, il ne donne jamais la réponse. Les contrôles n'écoutent aucun réseau :
ils donnent de faux paquets aux fonctions de l'étudiant. Le mot de passe « du professeur » n'entre jamais
dans la note : seul le code est jugé (la preuve du sniff en direct, c'est la capture postée dans Discord)."""
from __future__ import annotations

import logging
import sys
import types

from contexte import DONNEES, TRAVAIL, FichierIllisible, lire_yaml, mot, nombre, vide

logging.getLogger("scapy").setLevel(logging.ERROR)
from scapy.all import IP, TCP, UDP, Raw, rdpcap  # noqa: E402


def travail(n) -> dict:
    return lire_yaml(TRAVAIL / EXERCICES[n][0])


def charger(n) -> types.ModuleType:
    """Exécute le script de l'étudiant comme un module. Une erreur de syntaxe donne un message clair."""
    chemin = TRAVAIL / EXERCICES[n][0]
    m = types.ModuleType(chemin.stem)
    m.__file__ = str(chemin)
    try:
        exec(compile(chemin.read_text(encoding="utf-8"), chemin.name, "exec"), m.__dict__)
    except SyntaxError as e:
        raise FichierIllisible(f"travail/{chemin.name} n'est pas lisible (ligne {e.lineno}) : {e.msg}.") from e
    except Exception as e:
        raise FichierIllisible(f"travail/{chemin.name} s'arrête avant la fin : {type(e).__name__}, {e}") from e
    return m


def appel(r, m, nom: str, *args):
    """Appelle une fonction de l'étudiant. Une exception devient un message, pas une trace."""
    f = getattr(m, nom, None)
    if not callable(f):
        r.err(f"La fonction {nom} a disparu du fichier. make zero la remet.")
        return None
    try:
        return f(*args)
    except Exception as e:
        r.err(f"{nom} s'arrête sur une erreur : {type(e).__name__}, {e}")
        return None


def http(charge: bytes, dport: int = 80, sport: int = 50000):
    """Un faux paquet HTTP : une couche IP, une couche TCP, et des données (Raw)."""
    return IP(src="10.0.45.6", dst="10.0.45.4") / TCP(sport=sport, dport=dport) / Raw(load=charge)


def syn(src: str):
    """Un faux paquet SYN, comme ceux de l'inondation."""
    return IP(src=src, dst="10.0.45.4") / TCP(dport=80, flags="S")


def ex1(r) -> None:
    d = travail(1)
    r.verifie(mot(d.get("en_clair")) == "oui", "Q1 : regardez les requêtes affichées. Sont-elles lisibles telles quelles, sans déchiffrement ?")
    r.verifie(nombre(d.get("port")) == 80, "Q2 : c'est le port du serveur Web, celui du filtre « tcp port … » de l'écouteur.")
    r.verifie(mot(d.get("password_visible")) == "oui", "Q3 : laissez tourner make trafic un moment : une connexion sur quelques-unes contient password=.")
    r.info("En HTTP (sans le S de HTTPS), tout circule en clair : n'importe qui sur le chemin peut lire.")


def ex2(r) -> None:
    m = charger(2)
    r.verifie(appel(r, m, "est_http", http(b"GET /produits HTTP/1.1\r\n\r\n")), "Une requête avec des données vers le port 80 doit donner True.")
    r.verifie(not appel(r, m, "est_http", http(b"HTTP/1.0 200 OK\r\n\r\n", dport=50000, sport=80)), "La réponse du serveur (port de destination ≠ 80) n'est pas une requête : False.")
    r.verifie(not appel(r, m, "est_http", IP() / TCP(dport=80)), "Un paquet sans données (un SYN, par exemple) doit donner False : pensez à haslayer(Raw).")
    r.verifie(not appel(r, m, "est_http", IP() / UDP(dport=80) / Raw(load=b"x")), "Un paquet UDP doit donner False : pensez à haslayer(TCP).")
    r.info("Un filtre BPF (tcp port 80) fait un premier tri ; votre code affine, paquet par paquet.")


def ex3(r) -> None:
    m = charger(3)
    p1 = http(b"GET /connexion?utilisateur=prof&password=abricot HTTP/1.1\r\nHost: x\r\n\r\n")
    p2 = http(b"POST /connexion HTTP/1.1\r\n\r\nutilisateur=a&password=citron")
    r.verifie(mot(appel(r, m, "extraire", p1)) == "abricot", "extraire doit renvoyer le mot qui suit password= (ici : abricot), sans le reste de la ligne.")
    r.verifie(mot(appel(r, m, "extraire", p2)) == "citron", "Le mot peut être en fin de contenu (ici : citron). Coupez aussi sur l'espace, pas seulement sur &.")
    r.verifie(appel(r, m, "extraire", http(b"GET /produits HTTP/1.1\r\n\r\n")) is None, "Sans password=, extraire doit renvoyer None (le premier cas, déjà écrit).")
    r.verifie(appel(r, m, "extraire", IP() / TCP(dport=80)) is None, "Un paquet sans données (Raw) doit renvoyer None.")
    r.info("Le même principe sert à extraire un jeton, un cookie ou une clé d'API qui passerait en clair.")


def ex4(r) -> None:
    m = charger(4)
    a = appel(r, m, "fabriquer")
    if a is None or not hasattr(a, "haslayer"):
        r.err("fabriquer doit renvoyer un paquet, de la forme IP(...) / TCP(...). Remplacez None sur la ligne return.")
        return
    aa, bb = IP(bytes(a)), IP(bytes(appel(r, m, "fabriquer") or a))
    r.verifie(aa.haslayer(TCP) and aa[IP].dst == "10.0.45.4", "L'adresse de destination (dst) doit être CIBLE, le serveur 10.0.45.4.")
    r.verifie(aa.haslayer(TCP) and aa[TCP].dport == 80, "Le port de destination (dport) doit être 80.")
    r.verifie(aa.haslayer(TCP) and aa[TCP].flags == "S", "Le paquet doit porter le seul drapeau SYN, noté \"S\".")
    r.verifie(aa[IP].src != bb[IP].src, "L'adresse source doit être tirée au hasard : utilisez RandIP(), pas une adresse fixe.")
    r.info("Chaque SYN ouvre une connexion que le serveur garde à moitié ouverte : mille SYN l'encombrent.")


def ex5(r) -> None:
    m = charger(5)
    paquets = [syn("1.1.1.1")] * 3 + [syn("2.2.2.2")] * 2 + [IP() / TCP(flags="SA")]
    c = appel(r, m, "compter", paquets)
    c = dict(c) if c else {}
    r.verifie(c.get("1.1.1.1") == 3 and c.get("2.2.2.2") == 2 and len(c) == 2, "compter (déjà écrit) doit donner le nombre de SYN par adresse. make zero le remet s'il a changé.")
    r.verifie(appel(r, m, "alerte", [syn("3.3.3.3")] * 10, 100) == "", "Sous le seuil, alerte doit renvoyer une chaîne vide \"\".")
    msg = appel(r, m, "alerte", [syn(f"9.9.9.{i % 254 + 1}") for i in range(150)], 100)
    r.verifie(isinstance(msg, str) and msg.startswith("ALERTE"), "Au-dessus du seuil (ici 150 SYN > 100), alerte doit renvoyer un message commençant par \"ALERTE\".")
    r.verifie(appel(r, m, "alerte", [IP() / TCP(flags="SA")] * 200, 100) == "", "Les paquets qui ne sont pas des SYN seuls ne doivent pas compter : servez-vous de est_syn.")
    r.info("Compter par adresse ne voit rien quand l'attaquant change d'adresse ; le total global, lui, explose.")


def exA(r) -> None:
    m = charger("A")
    synth = [syn("5.5.5.5"), IP(src="6.6.6.6") / TCP(flags="SA"), syn("5.5.5.5")]
    s = appel(r, m, "sources_syn", synth)
    r.verifie(isinstance(s, set) and s == {"5.5.5.5"}, "sources_syn doit renvoyer l'ensemble des IP source des SYN, sans doublon et sans les paquets qui ne sont pas des SYN.")
    paquets = rdpcap(str(DONNEES / "capture_syn.pcap"))
    r.verifie(isinstance(appel(r, m, "sources_syn", paquets), set) and len(appel(r, m, "sources_syn", paquets)) == 120,
              "Sur la capture, sources_syn doit trouver 120 adresses différentes.")
    r.verifie(nombre(getattr(m, "NOMBRE_SOURCES", 0)) == 120, "NOMBRE_SOURCES : recopiez le nombre d'adresses affiché par le script (120).")
    seuil = nombre(getattr(m, "SEUIL_CHOISI", 0))
    r.verifie(seuil is not None and 10 < seuil <= 120, "SEUIL_CHOISI : un nombre entre une dizaine (de vrais visiteurs) et 120 (l'attaque mesurée).")
    r.info("Un bon seuil sépare le pic d'une attaque du pic d'une journée chargée : il se règle en observant.")


EXERCICES = {
    1: ("ex1_observer.yaml", "Observer le trafic en clair", ex1),
    2: ("ex2_http.py", "Reconnaître les requêtes HTTP", ex2),
    3: ("ex3_password.py", "Retrouver le mot de passe", ex3),
    4: ("ex4_attaque.py", "Simuler une attaque par SYN", ex4),
    5: ("ex5_detecteur.py", "Détecter l'attaque (seuil global)", ex5),
    "A": ("exA_proteger.py", "Expert : bien choisir le seuil", exA),
}
