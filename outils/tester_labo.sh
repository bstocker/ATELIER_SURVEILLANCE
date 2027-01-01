#!/usr/bin/env bash
# make tester, seconde partie : rejoue les solutions dans le vrai laboratoire, avec de vrais paquets.
# Attention : remet le laboratoire à neuf. À lancer dans un Codespace (ou un conteneur privilégié).
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
rates=0
controle() { if [ "$1" = 0 ]; then echo "  ✓ $2"; else echo "  ✗ $2"; rates=$((rates + 1)); fi; }
sur() { ip netns exec "noeud$1" "${@:2}" 2>/dev/null; }
echo; echo "Dans le laboratoire"

bash outils/labo.sh labo >/dev/null; controle $? "make labo crée le réseau"
bash outils/labo.sh serveur >/dev/null; sleep 1
sur 3 python3 -c "import urllib.request as u; print(u.urlopen('http://10.0.45.4/', timeout=3).read().decode())" | grep -q "Mon site Web"
controle $? "le serveur Web répond sur le nœud 1"

bash outils/labo.sh trafic >/dev/null; sleep 2
attendu=$(python3 outils/secret.py)
trouve=$(sur 1 timeout 20 python3 -c "
import sys; sys.path.insert(0, 'rattrapage')
from scapy.all import sniff
import ex3_password as e
vus = []
sniff(filter='tcp port 80', iface='eth0', timeout=16, store=0,
      prn=lambda p: vus.append(e.extraire(p)) if e.extraire(p) else None)
print(next((v for v in vus if v), ''))
")
[ -n "$attendu" ] && [ "$trouve" = "$attendu" ]; controle $? "le mot de passe ($attendu) passe en clair et se retrouve par le sniff"

sur 2 env NOEUD=2 python3 rattrapage/ex4_attaque.py >/dev/null &
alerte=$(sur 1 timeout 30 python3 -c "
import sys; sys.path.insert(0, 'rattrapage')
from scapy.all import sniff
import ex5_detecteur as d
paquets = sniff(filter='tcp', iface='eth0', timeout=22, store=1)
print(d.alerte(paquets, 100))
")
wait 2>/dev/null
echo "$alerte" | grep -q "ALERTE"; controle $? "l'attaque par SYN déclenche l'alerte du détecteur"

python3 rattrapage/exA_proteger.py | grep -q "120 paquets SYN"; controle $? "l'expert retrouve 120 adresses dans la capture"

bash outils/labo.sh labo >/dev/null; controle $? "make labo remet le réseau à neuf"
[ "$rates" = 0 ] && echo && echo "Le laboratoire fonctionne." || { echo; echo "$rates contrôle(s) en échec."; exit 1; }
