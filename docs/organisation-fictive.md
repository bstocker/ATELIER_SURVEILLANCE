# L'organisation fictive du fil rouge : Maison Tilvert

> Décor commun à **tous les ateliers** du cours. Noms, comptes et incidents sont **fictifs**.

## 1. Qui est-elle ?

Maison Tilvert vend des plantes et du matériel de jardin, en ligne et dans ses magasins.

| Élément | Valeur |
|---|---|
| Sites | 1 siège, 1 entrepôt, 4 magasins |
| Salariés | 120 |
| Équipe informatique | 5 personnes, dont vous, en alternance |

## 2. Les outils et systèmes

| Nom | À quoi il sert | Fait utile |
|---|---|---|
| Boutique | Le site de vente en ligne | Les mots de passe y sont hachés en SHA-256, sans sel |
| Portail du personnel | Un site interne, en HTTP | La connexion se fait en clair, sans HTTPS |
| Réseau du siège | Relie les postes, le serveur et la passerelle | Adresses de 10.0.45.1 à 10.0.45.254 |
| Client de sauvegarde | Copie les postes vers le serveur | Il se télécharge depuis le site officiel ou depuis un miroir |

## 3. L'incident de départ

Un lundi matin, un extrait de la base des comptes internes apparaît sur un forum. Les mots de passe n'y sont pas en clair : seuls leurs
hash SHA-256 sont publiés. Le directeur s'en félicite : « Ils sont chiffrés, nous ne risquons rien. »
L'équipe informatique, elle, n'en est pas si sûre.

## 4. Séance 1 : hachage et signature

On vous confie trois questions :

1. Que peut faire un attaquant avec ces hash ? (exercices 1 et 2)
2. Comment savoir si un mot de passe a déjà fuité, sans le donner à personne ? (exercice 3)
3. Comment être sûr qu'un fichier téléchargé est le bon, et qu'il vient de la bonne personne ? (exercices 4 et 5)

## 5. Séance 2 : un inconnu sur le réseau

Un salarié de la comptabilité se plaint : sa connexion coupe par moments. Le même jour, quelqu'un a vu un ordinateur inconnu branché dans
la salle de réunion. L'équipe informatique n'a aucune liste à jour des machines du siège.

On vous confie trois questions :

1. Quels services le serveur laisse-t-il ouverts ? (exercices 1 et 2)
2. Quelles machines sont présentes sur le réseau ? (exercice 3)
3. Un poste peut-il se faire passer pour un autre, et comment le voir ? (exercices 4 et 5)

L'équipe vous a donné son accord écrit pour analyser ce réseau, et seulement celui-ci.

## 6. Séance 3 : surveiller et défendre le serveur Web

Le portail du personnel de Maison Tilvert tourne en HTTP, sans HTTPS. L'équipe veut comprendre ce qu'un curieux pourrait y lire au passage,
puis ce qui se passerait si le serveur était pris pour cible. Un matin de test, le serveur devient brièvement injoignable : des milliers de
connexions à moitié ouvertes arrivent d'un peu partout.

On vous confie trois questions :

1. Que voit-on passer sur un serveur Web quand tout circule en clair ? (exercices 1 à 3)
2. À quoi ressemble une attaque par saturation, vue depuis le serveur ? (exercice 4)
3. Comment la détecter automatiquement, même quand l'attaquant change d'adresse à chaque paquet ? (exercice 5)

Tout se passe dans le laboratoire isolé, sur **votre propre serveur**. L'équipe vous a donné son accord écrit pour ces tests, et seulement sur ce réseau.
