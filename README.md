# Atelier 3 : surveiller et défendre son serveur Web

**Sécurité avec Python · Séance 3**

Le portail du personnel de Maison Tilvert tourne en HTTP, sans HTTPS. Vous allez écouter ce qui circule sur le serveur, y retrouver un mot
de passe qui passe en clair, puis simuler une attaque qui le sature avant d'écrire le script qui donne l'alerte.

📄 Le contexte est dans [`docs/organisation-fictive.md`](docs/organisation-fictive.md) : lisez la **section 6** (1 min).

> ⚠️ **Écouter un réseau ou attaquer un serveur sans autorisation est puni par la loi.** Tout se passe ici dans le laboratoire,
> qui est isolé d'Internet, et **contre votre propre serveur**. Ne lancez jamais l'exercice 4 ailleurs.

---

## Démarrer

1. Sur la page GitHub de ce dépôt : **Use this template → Create a new repository**. Choisissez votre compte et laissez **Public**.
2. Dans votre dépôt : **Code → Codespaces → Create codespace on main**.
3. Dans le terminal, créez le réseau du laboratoire :

```bash
make labo
```

4. Dans le **canal général de ce Discord**, publiez **l'adresse de votre dépôt**.

> **Le Codespace s'est mis en veille ?** Le laboratoire disparaît, pas vos fichiers. Rechargez la page, puis retapez `make labo`.

## Le laboratoire

`make labo` crée ces machines dans votre Codespace. Chacune a sa carte réseau `eth0`. Elles ne voient pas Internet.

![Le laboratoire : trois nœuds et une passerelle reliés par un commutateur, dans le Codespace isolé](docs/laboratoire.svg)

| Machine | Adresse IP | Rôle | Pour y entrer |
|---|---|---|---|
| Nœud 1 | 10.0.45.4 | Votre serveur Web, et le poste où vous écoutez | `make noeud N=1` |
| Nœud 2 | 10.0.45.5 | L'attaquant (exercices 4 et 5) | `make noeud N=2` |
| Nœud 3 | 10.0.45.6 | Les visiteurs du site | |
| Passerelle | 10.0.45.1 | La sortie du réseau | |

Deux commandes montent la scène, une fois le laboratoire créé :

```bash
make serveur
```

```bash
make trafic
```

`make serveur` monte le site sur le nœud 1. `make trafic` fait arriver les visiteurs depuis le nœud 3, et le professeur qui se connecte de
temps en temps. Pour tout arrêter : `make arret`. Pour tout remettre à neuf : `make labo`.

**Regardez toujours le début de la ligne du terminal :**

- `[nœud 1]` : vous êtes sur le nœud 1. Tapez `exit` pour en sortir.
- pas de `[nœud …]` : vous êtes dans le Codespace. C'est ici que l'on tape les commandes `make`.

## Comment ça marche

- Chaque exercice a **un fichier** dans `travail/`. Cherchez les mentions `À COMPLÉTER`.
- Une fonction rend ce qui est écrit après `return`. Tant qu'elle contient `return None` (ou `return ""`), elle ne rend rien d'utile.
- **Copiez une seule commande à la fois** dans le terminal, et attendez son résultat avant la suivante.
- `make check` montre où vous en êtes. `make check EX=2` explique ce qui reste à corriger dans l'exercice 2.
- **Bloqué ?** `make rattrapage EX=2` charge la solution des exercices 1 à 2 que vous n'avez pas réussis.
- **Un fichier est abîmé ?** `make zero EX=2` le remet dans son état de départ.
- **Astuce :** le bouton **+** du terminal en ouvre un second. Gardez-en un sur un nœud et un dans le Codespace. Pour écouter pendant
  qu'une autre chose tourne, il vous faudra souvent deux terminaux.

## Les exercices

| # | Exercice | Durée | Guidage | Preuve |
|---|---|---|---|---|
| 0 | Démarrer le laboratoire | 10 min | ●●● | Capture Discord n° 1 : le trafic en clair |
| 1 | Observer le trafic en clair | 20 min | ●●● | |
| 2 | Reconnaître les requêtes HTTP | 25 min | ●●○ | |
| 3 | Retrouver le mot de passe | 30 min | ●●○ | Capture Discord n° 2 : le mot de passe trouvé |
| 4 | Simuler une attaque par SYN | 30 min | ●●○ | Capture Discord n° 3 : l'observation tcpdump |
| 5 | Détecter l'attaque → **livrable n° 3** | 35 min | ●○○ | Capture Discord n° 4 : l'alerte |
| A | Parcours expert : bien choisir le seuil | libre | ○○○ | |

---

### Exercice 1 : observer le trafic en clair
**Où travailler :** vous écoutez sur le nœud 1, et vous notez vos réponses dans `travail/ex1_observer.yaml`.

**Étape 1.** Si ce n'est pas déjà fait, montez le site et lancez les visites, **depuis le Codespace** :

```bash
make serveur
```

```bash
make trafic
```

**Étape 2.** Entrez sur le nœud 1 :

```bash
make noeud N=1
```

**Étape 3.** Lancez l'écouteur tout prêt. Il affiche chaque requête qui arrive sur le port 80 :

```bash
python3 outils/ecouter.py
```

**Étape 4.** Regardez défiler les requêtes une quinzaine de secondes, puis répondez aux **questions 1 à 3**. Arrêtez l'écouteur avec `Ctrl+C`.

📸 **Discord :** une capture du trafic qui défile en clair, dans le canal général de ce Discord.

**Étape 5.** Dans le terminal du Codespace, vérifiez :

```bash
make check EX=1
```

<details><summary>💡 Indices</summary>

- Question 1 : le texte des requêtes (`GET /produits ...`) est directement lisible, sans rien déchiffrer.
- Question 3 : laissez tourner un peu. Le professeur ne se connecte qu'une fois sur plusieurs requêtes.
</details>

### Exercice 2 : reconnaître les requêtes HTTP
**Où travailler :** vous complétez `travail/ex2_http.py`, puis vous le lancez sur le nœud 1.

L'écouteur de l'exercice 1 affiche tout. Vous allez écrire la règle qui reconnaît une requête HTTP.

**Étape A.** Complétez `est_http`. Le paquet est une requête HTTP s'il réunit **trois conditions**, reliées par `and` :
il porte des données (`paquet.haslayer(Raw)`), elles voyagent en TCP (`paquet.haslayer(TCP)`), et le port de destination est 80
(`paquet[TCP].dport == 80`). Écrivez-les à la place de `None`, sur la ligne `return`.

**Étape B.** Lancez le script **sur le nœud 1**, pendant que `make trafic` tourne :

```bash
python3 travail/ex2_http.py
```

Vous ne devez voir que les requêtes des visiteurs, une par ligne. Arrêtez avec `Ctrl+C`.

**Étape C.** Dans le terminal du Codespace, vérifiez :

```bash
make check EX=2
```

<details><summary>💡 Indices</summary>

- Trois conditions reliées par `and` donnent une seule réponse `True` ou `False` : `a and b and c`.
- La réponse du serveur part **du** port 80 (`sport`), pas **vers** le port 80 (`dport`) : elle ne doit pas passer.
</details>

### Exercice 3 : retrouver le mot de passe
**Où travailler :** vous complétez `travail/ex3_password.py`, puis vous le lancez sur le nœud 1.

De temps en temps, le professeur se connecte : sa requête contient `password=...`. À vous d'aller chercher cette valeur.

**Étape A.** Complétez `extraire`. Le premier cas vous est donné : si `password=` n'est pas dans le contenu, on renvoie `None`.
Écrivez la suite : récupérez ce qui suit `password=`, puis coupez avant le premier `&` ou la première espace. L'indice du fichier
vous donne les trois coupes à enchaîner.

**Étape B.** Lancez le script **sur le nœud 1**, pendant que `make trafic` tourne, et patientez jusqu'à voir le mot apparaître :

```bash
python3 travail/ex3_password.py
```

📸 **Discord :** le mot de passe trouvé, avec une capture de votre écran, dans le canal général de ce Discord.

**Étape C.** Dans le terminal du Codespace, vérifiez :

```bash
make check EX=3
```

<details><summary>💡 Indices</summary>

- `contenu.split("password=", 1)[1]` donne tout ce qui suit la clé. Enchaînez `.split("&")[0]` puis `.split()[0]`.
- Rien n'apparaît ? Le professeur se connecte rarement : laissez tourner, ou vérifiez que `make trafic` tourne toujours.
</details>

### Exercice 4 : simuler une attaque par SYN
**Où travailler :** vous complétez `travail/ex4_attaque.py`, vous le lancez depuis le nœud 2, et vous observez sur le nœud 1.

> ⚠️ Cette attaque ne doit viser que **votre serveur** (nœud 1), **dans ce laboratoire**. Jamais une machine réelle.

Le principe : ouvrir des milliers de connexions à moitié, chacune avec une fausse adresse source, pour submerger le serveur.

**Étape A.** Complétez `fabriquer` : un paquet `IP(...) / TCP(...)`, avec `src=RandIP()` (adresse au hasard) et `dst=CIBLE`, puis
`dport=80` et `flags="S"`. Écrivez-le à la place de `None`.

**Étape B.** Ouvrez un terminal **sur le nœud 1** et lancez l'observation du trafic avec tcpdump :

```bash
tcpdump -i eth0 tcp and port 80
```

**Étape C.** Ouvrez un second terminal (bouton **+**) **sur le nœud 2**, et lancez l'attaque :

```bash
make noeud N=2
```

```bash
python3 travail/ex4_attaque.py
```

Sur le nœud 1, tcpdump affiche une avalanche de SYN venant d'adresses toutes différentes. Arrêtez tcpdump avec `Ctrl+C`.

📸 **Discord :** une capture de l'avalanche observée par tcpdump, dans le canal général de ce Discord.

**Étape D.** Dans le terminal du Codespace, vérifiez :

```bash
make check EX=4
```

<details><summary>💡 Indices</summary>

- Le `/` empile les couches : `IP(src=RandIP(), dst=CIBLE) / TCP(dport=80, flags="S")`.
- `RandIP()` tire une adresse différente à chaque paquet : c'est ce qui rend l'attaquant difficile à repérer un par un.
</details>

### Exercice 5 : détecter l'attaque
**Où travailler :** vous complétez `travail/ex5_detecteur.py`, puis vous le lancez sur le nœud 1.

Compter les SYN **par adresse** ne sert à rien : l'attaquant en change à chaque paquet. La parade est de compter **tous** les SYN
ensemble, et de donner l'alerte si leur nombre dépasse un seuil.

**Étape A.** Regardez `compter` et `est_syn` : elles sont déjà écrites. Complétez `alerte` : comptez le nombre **total** de paquets SYN,
et si ce total dépasse `seuil`, renvoyez un message commençant par `"ALERTE"` ; sinon, renvoyez `""`.

**Étape B.** Sur le nœud 1, lancez le détecteur : il écoute 20 secondes.

```bash
python3 travail/ex5_detecteur.py
```

**Étape C.** Tout de suite, sur le nœud 2, relancez l'attaque de l'exercice 4 :

```bash
python3 travail/ex4_attaque.py
```

Le détecteur affiche le compte, puis la ligne `ALERTE`. S'il a fini d'écouter avant l'attaque, relancez-le.

📸 **Discord :** une capture où l'on voit la ligne `ALERTE`, dans le canal général de ce Discord.

**Étape D.** Dans le terminal du Codespace, vérifiez, puis produisez le livrable :

```bash
make check EX=5
```

```bash
make livrable
```

<details><summary>💡 Indices</summary>

- Un total se calcule avec `sum(1 for p in paquets if est_syn(p))`.
- « Trafic normal » alors qu'une attaque tourne ? Le détecteur a peut-être fini d'écouter : relancez l'étape B, puis vite l'étape C.
</details>

---

## Pour aller plus loin

### Parcours expert A : bien choisir le seuil
**Où travailler :** vous complétez `travail/exA_proteger.py`, puis vous le lancez dans le terminal du Codespace.

Un seuil trop bas donne l'alerte pour un simple pic de visites ; trop haut, il laisse passer l'attaque. Une capture d'une vraie attaque
est dans `donnees/capture_syn.pcap`. Complétez `sources_syn`, lisez le nombre d'adresses que le script affiche, puis remplissez
`NOMBRE_SOURCES` et proposez un `SEUIL_CHOISI`.

```bash
python3 travail/exA_proteger.py
```

```bash
make check EX=A
```

<details><summary>💡 Indices</summary>

- Un ensemble se construit par compréhension : `{p[IP].src for p in paquets if est_syn(p)}`.
- Un bon seuil est bien au-dessus d'une dizaine de vrais visiteurs, et bien en dessous des 120 adresses de l'attaque.
</details>

---

## Avant de partir

1. Dans le terminal du Codespace, `make check` : les exercices 1 à 5 sont en vert.
2. Envoyez votre travail sur GitHub :

```bash
git add . && git commit -m "Fin de l'atelier" && git push
```

3. Sur GitHub, l'onglet **Actions** affiche une coche verte.
4. Arrêtez votre Codespace sur github.com/codespaces, pour ne pas consommer vos heures gratuites.

---

<details><summary>💻 Je n'ai que mon VS Code</summary>

`make labo` a besoin de Linux. Avec Docker Desktop et l'extension **Dev Containers**, ouvrez le dossier puis choisissez
**Reopen in Container**. Sinon, ouvrez un Codespace.
</details>
