#!/usr/bin/env bash
# Le laboratoire : un petit réseau virtuel, dans votre Codespace, sans accès à Internet.
#   noeud1 10.0.45.4 (serveur Web)   noeud2 10.0.45.5 (attaquant)   noeud3 10.0.45.6 (visiteurs)   passerelle 10.0.45.1
# Chaque nœud est un « espace réseau » Linux (ip netns) : il a sa carte eth0, sa MAC et son adresse IP.
set -Eeuo pipefail
ICI=$(cd "$(dirname "$0")" && pwd)
RACINE=$(dirname "$ICI")
trap 'echo "Le laboratoire a échoué à la ligne $LINENO : $BASH_COMMAND"' ERR

existe() { ip netns list 2>/dev/null | grep -qw "$1"; }

ajouter() {   # ajouter 1  ->  noeud1, 10.0.45.4, 02:42:0a:00:2d:04
  local n=$1 h=$(( $1 + 3 ))
  ip netns add "noeud$n"
  # Le câble est créé dans le commutateur, puis une extrémité part dans le nœud et y prend le nom eth0.
  # Créé directement sous ce nom, il entrerait en conflit avec la carte eth0 du Codespace.
  ip -n commutateur link add "port$n" type veth peer name "cable$n"
  ip -n commutateur link set "cable$n" netns "noeud$n"
  ip -n "noeud$n" link set "cable$n" name eth0
  ip -n "noeud$n" link set lo up
  ip netns exec "noeud$n" sysctl -qw net.ipv6.conf.all.disable_ipv6=1 2>/dev/null || true
  ip -n "noeud$n" link set eth0 address "02:42:0a:00:2d:0$h"
  ip -n "noeud$n" addr add "10.0.45.$h/24" dev eth0
  ip -n "noeud$n" link set eth0 up
  ip -n commutateur link set "port$n" master br0 up
}

detruire() {
  for ns in noeud1 noeud2 noeud3 commutateur; do
    if existe "$ns"; then
      ip netns pids "$ns" | xargs -r kill 2>/dev/null || true
      ip netns del "$ns"
    fi
  done
}

labo() {
  detruire
  if ! ip netns add commutateur 2>/dev/null; then
    echo "Impossible de créer le réseau ici. Ouvrez l'atelier dans un Codespace (voir le début du README)."
    exit 1
  fi
  ip netns exec commutateur sysctl -qw net.ipv6.conf.all.disable_ipv6=1 2>/dev/null || true
  ip -n commutateur link add br0 address 02:42:0a:00:2d:01 type bridge
  ip -n commutateur addr add 10.0.45.1/24 dev br0
  ip -n commutateur link set br0 up
  for n in 1 2 3; do ajouter "$n"; done
  echo "Laboratoire prêt : réseau 10.0.45.0/24"
  echo "  noeud1  10.0.45.4   le serveur Web (votre poste)"
  echo "  noeud2  10.0.45.5   l'attaquant"
  echo "  noeud3  10.0.45.6   les visiteurs du site"
  echo "Étapes : make serveur (monte le site), make trafic (lance les visites), puis make noeud N=1 pour écouter."
}

serveur() {
  existe noeud1 || { echo "Le laboratoire n'existe pas encore : tapez make labo"; exit 1; }
  ip netns pids noeud1 | xargs -r kill 2>/dev/null || true   # arrête un serveur déjà monté
  ip netns exec noeud1 setsid python3 -m http.server 80 --directory "$RACINE/donnees/site" >/dev/null 2>&1 </dev/null &
  sleep 1
  echo "Serveur Web monté sur le nœud 1 : http://10.0.45.4/"
  echo "Pour l'arrêter : make arret (ou make labo pour tout remettre à neuf)."
}

trafic() {
  existe noeud3 || { echo "Le laboratoire n'existe pas encore : tapez make labo"; exit 1; }
  ip netns pids noeud3 | xargs -r kill 2>/dev/null || true   # arrête un trafic déjà lancé
  ip netns exec noeud3 setsid python3 "$ICI/trafic.py" >/dev/null 2>&1 </dev/null &
  echo "Les visiteurs arrivent sur le site. Le professeur s'y connecte de temps en temps."
  echo "Sur le nœud 1, écoutez le trafic : make noeud N=1"
}

arret() {
  for ns in noeud1 noeud3; do existe "$ns" && ip netns pids "$ns" | xargs -r kill 2>/dev/null || true; done
  echo "Serveur et trafic arrêtés. make serveur et make trafic pour les relancer."
}

case "${1:-}" in
  labo) labo ;;
  serveur) serveur ;;
  trafic) trafic ;;
  arret) arret ;;
  noeud)
    n=${2:-1}
    if ! existe "noeud$n"; then
      echo "Le nœud $n n'existe pas. Tapez d'abord make labo, puis choisissez N=1, 2 ou 3."
      exit 1
    fi
    cd "$RACINE"
    NOEUD=$n exec ip netns exec "noeud$n" bash --rcfile "$ICI/noeud.rc" -i ;;
  *) echo "Usage : labo.sh labo | serveur | trafic | arret | noeud N"; exit 1 ;;
esac
