# Commandes de l'atelier (tapez `make` pour l'aide)
PY := $(shell for p in python3 /usr/bin/python3; do $$p -c 'import yaml, scapy' 2>/dev/null && echo $$p && break; done)
PY := $(or $(PY),python3)
# Créer un réseau et envoyer des trames demande les droits d'administrateur.
SUDO := $(shell [ "$$(id -u)" = 0 ] || echo sudo)
EX ?=
N ?= 1

.PHONY: aide check labo noeud serveur trafic arret rattrapage zero livrable tester

aide:
	@echo "  make labo              crée le réseau du laboratoire, ou le remet à neuf"
	@echo "  make serveur           monte le serveur Web sur le nœud 1"
	@echo "  make trafic            lance les visites du site depuis le nœud 3"
	@echo "  make noeud N=1         ouvre un terminal sur le nœud 1 (exit pour en sortir)"
	@echo "  make arret             arrête le serveur et le trafic"
	@echo "  make check             montre où vous en êtes (EX=2 pour le détail d'un exercice)"
	@echo "  make rattrapage EX=2   charge la solution des exercices 1 à 2 non réussis"
	@echo "  make zero EX=2         remet le fichier de l'exercice 2 à son état de départ"
	@echo "  make livrable          produit le bilan dans le dossier livrables"

labo serveur trafic arret:
	@$(SUDO) bash outils/labo.sh $@ || true

noeud:
	@$(SUDO) bash outils/labo.sh noeud $(N) || true

check:
	@$(PY) outils/verifier.py $(EX) || true

rattrapage zero:
	@$(PY) outils/rattrapage.py $@ $(EX) || true

livrable:
	@$(PY) outils/livrable.py || true

# Pour le formateur, avant de publier : rejoue l'atelier dans une copie temporaire, puis dans le laboratoire.
tester:
	@$(PY) outils/tester.py
	@$(SUDO) bash outils/tester_labo.sh
