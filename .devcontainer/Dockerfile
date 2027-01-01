FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04
# iproute2 crée les nœuds du laboratoire, tcpdump sert à observer l'attaque et à Scapy pour filtrer les captures.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends make python3 python3-pip python3-yaml iproute2 iputils-ping tcpdump \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m pip install --no-cache-dir --break-system-packages scapy==2.8.0
