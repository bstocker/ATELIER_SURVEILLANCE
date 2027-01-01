"""Chemins, lecture des fichiers et petits outils communs. Rien à changer ici d'un atelier à l'autre."""
from __future__ import annotations

import csv
import sys
import unicodedata
from datetime import date
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
TRAVAIL, DONNEES, LIVRABLES, RATTRAPAGE = RACINE / "travail", RACINE / "donnees", RACINE / "livrables", RACINE / "rattrapage"
VERT, ROUGE, GRIS, GRAS, FIN = "\033[32m", "\033[31m", "\033[90m", "\033[1m", "\033[0m"
sys.dont_write_bytecode = True


class FichierIllisible(Exception):
    """Un fichier de travail n'est pas un YAML valide."""


def lire_csv(nom: str) -> list[dict]:
    with open(DONNEES / nom, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def lire_yaml(chemin: Path) -> dict:
    if not chemin.exists():
        return {}
    try:
        d = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        ou = f" (vers la ligne {m.line + 1})" if m else ""
        raise FichierIllisible(f"{chemin.parent.name}/{chemin.name} n'est pas lisible{ou}. "
                               "Vérifiez les espaces en début de ligne, les « : » et les crochets.") from e
    return d if isinstance(d, dict) else {}


def vide(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or v == []


def mot(v) -> str:
    """Minuscules, sans accents ni espaces autour. YAML lit yes/no comme vrai/faux : on les ramène à oui/non."""
    if isinstance(v, bool):
        return "oui" if v else "non"
    t = unicodedata.normalize("NFD", str(v if v is not None else "").strip().lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def liste(v) -> list:
    return [] if vide(v) else v if isinstance(v, list) else [v]


def codes(v) -> set[str]:
    """Une liste de codes, en majuscules : [eq-03, EQ-07] devient {"EQ-03", "EQ-07"}."""
    return {str(x).strip().upper() for x in liste(v) if not vide(x)}


def dico(v) -> dict:
    return v if isinstance(v, dict) else {}


def nombre(v) -> float | None:
    if isinstance(v, str):
        try:
            v = float(v.replace(",", ".").replace("%", "").strip())
        except ValueError:
            return None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def jour(v) -> date | None:
    try:
        return date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None
