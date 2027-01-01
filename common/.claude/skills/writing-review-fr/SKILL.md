---
name: writing-review-fr
description: Relire un texte en français écrit par une IA (note Markdown, documentation, README, textes d'un site, description de PR, ticket, rapport) selon les thèmes d'écriture de Michel (lecteur et contexte, structure visible, preuves en lien, phrases complètes, voix active) et repérer les phrases trop comprimées, puis signaler chaque phrase ou puce qu'il réécrirait, avec la raison et une proposition. À utiliser pour « relis les textes », « vérifie le style », « est-ce lisible », et de soi-même sur tout long texte en français avant de le publier. Pour un texte en anglais, utiliser writing-review.
allowed-tools: Bash, Read
---

## Quand l'utiliser

- **Sur demande :** « relis <fichier / PR / document> ». Donner les remarques, ne rien changer sans demande.
- **Avant de publier :** après avoir écrit une description de PR, une note, une documentation, un ticket ou un rapport de plus de 10 lignes environ, relire son propre brouillon, appliquer les réécritures, puis publier. Ne pas montrer la relecture sans demande.
- **Texte de Michel :** signaler les défauts, mais garder ses mots et son style quand il corrige un texte à la main. Ne jamais défaire ses corrections.

## Méthode

1. Récupérer le texte : un chemin de fichier, `gh api repos/<propriétaire>/<dépôt>/pulls/<n> --jq .body`, ou son propre brouillon. Sauter les blocs de code, les tableaux de données, l'en-tête YAML et les citations d'autres personnes.
2. Chercher la ligne qui nomme les lecteurs (T1). Si elle manque, la première remarque demande de l'ajouter. Juger tout le reste du point de vue de ces lecteurs. Les textes d'une interface (boutons, menus, messages) n'ont pas besoin de cette ligne : leur lecteur est l'utilisateur de la page.
3. Lancer le contrôle des mots, qui donne les règles mécaniques avec les numéros de ligne :
   ```
   ~/.claude/skills/writing-review/scripts/word_check.py --lang fr FICHIER   # ou - pour l'entrée standard
   ```
   Le script appartient au skill anglais `writing-review`, dans le dossier voisin de celui-ci. Sans installation dans `~/.claude`, prendre le même script dans le clone des dotfiles.
4. Lire le texte comme ce lecteur, qui n'a pas vu la session où l'IA l'a écrit. Appliquer les contrôles ci-dessous. [examples.md](examples.md) donne de mauvais et de bons exemples pour chacun : le lire avant la première relecture d'une session.
5. Ne signaler que ce qui mérite une réécriture. Faire un bloc par phrase ou par puce, même avec plusieurs remarques. Quand une réécriture demande un fait absent du texte (le sens d'un sigle, le lien qui prouve une affirmation), écrire `<à compléter>` : ne jamais deviner. Une réécriture peut être plus longue que l'original : ne jamais supprimer un mot de liaison pour gagner de la place.

## Contrôles

### T1 Lecteur et contexte

Le texte nomme ses lecteurs près du début : joueurs, contributeurs, amis, futurs mainteneurs, agents IA. Signaler ensuite :
- un sigle sans sa forme longue à la première utilisation ;
- un système, une technologie, un outil interne ou un nom inventé sans courte définition ni lien à la première utilisation, sauf si le lecteur nommé le connaît ;
- tout ce que seule la session d'écriture explique : numéros d'essai, codes de brouillon (B1, C3), « les deux tâches », « la présentation convenue », notes sur ce que l'auteur a vérifié.

### T2 Structure visible

La mise en page montre comment l'information s'organise. Signaler :
- une puce ou un paragraphe qui traite deux sujets ou plus : le couper en lignes ou en sous-puces ;
- une phrase à plusieurs propositions (trois virgules ou plus, un point-virgule, des parenthèses imbriquées, « donc ... ce qui ... ») : la couper, ou enlever la partie secondaire ;
- une action attendue du lecteur au milieu d'un paragraphe : la mettre au début ou sur sa propre ligne.

### T3 Preuves en lien sur les mots

Chaque affirmation tirée d'un message, d'un ticket, d'une page web, d'une requête ou d'un tableau de bord porte un lien vers sa source. Signaler :
- une affirmation sans lien vers sa source ;
- des mots ajoutés pour porter un lien : « ([ticket] [commentaire]) », « (voir le fil) », « (source : ...) ». Déplacer le lien sur les mots qui affirment ;
- une copie de ce que le lien montre déjà (date, responsable, état d'un ticket).

Les fichiers et les fonctions d'une description de PR n'ont pas besoin de lien : le diff les montre.

### T4 Phrases complètes

Chaque phrase a un sujet, un verbe et un complément. Signaler :
- une ligne sans verbe qui énonce des faits (« **597 favoris** dans environ 80 dossiers. ») ;
- « il », « elle », « cela », « ceux-ci », « ce dernier », « le point 3 », « la veille » quand le lecteur peut hésiter. Nommer la chose.

Les titres, les étiquettes avant deux-points, les boutons et les cellules de tableau ne sont pas des phrases. Une consigne à l'infinitif (« Choisir une cible ») est une phrase complète.

### T5 Voix active

Le sujet de la phrase fait l'action. Signaler :
- une forme passive (« est calculé par », « ont été ajoutés ») : prendre comme sujet celui qui agit ;
- un verbe pronominal de sens passif (« se gardent en favori », « s'envoient », « se fait ») : dire qui agit, ou passer à l'infinitif ;
- « on » ou « il est possible de » quand le lecteur agit : écrire « vous pouvez » ou l'infinitif.

Garder un participe qui décrit un état (« la partie est terminée ») et un verbe pronominal dont le sujet agit (« le joueur se défausse »).

### C Phrases trop comprimées

Les IA récentes mettent trop d'idées en peu de mots, ce qui rend un texte [difficile à comprendre](https://arxiv.org/html/2610.29162v1). L'étude porte sur l'anglais ; cette liste l'adapte au français. Chercher chaque défaut l'un après l'autre. Signaler :
- **Noms empilés :** des noms collés sans préposition (« la politique cache session »), ou une chaîne de trois « de » ou plus (« la mise à jour de la liste des règles de calcul des taux »). Rétablir les prépositions, ou remplacer un nom par un verbe.
- **Mot de liaison supprimé :** deux idées séparées par deux-points, une virgule ou une barre oblique, sans dire leur rapport (« Import en échec : carte double »). Écrire « parce que », « donc », « mais », « qui ».
- **Nom transformé en verbe :** « calendariser », « ticketer ». Prendre le verbe courant.
- **Objet qui agit comme une personne :** « la configuration veut un chemin », « la fonction avale l'erreur ». Dire ce que le lecteur doit faire, ou ce qui se passe. Garder les verbes habituels d'un logiciel (« lit », « renvoie », « affiche »).
- **Mots liés trop éloignés :** une longue incise entre le sujet et son verbe, ou entre le verbe et son complément. Les rapprocher, ou couper la phrase.
- **Association de mots inhabituelle :** deux mots rarement employés ensemble, ou une tournure copiée de l'anglais (« adresser un problème », « faire sens »). Prendre la formule courante (« traiter un problème », « avoir du sens »).

Les titres, les étiquettes, les boutons et les cellules de tableau peuvent rester courts.

### B Récit de trop

Une règle ou un fait suivi de l'histoire de sa découverte (« confirmé en direct le... », « nous l'avons vu quand... »). Garder la règle, couper l'histoire. Une courte raison qui aide le prochain lecteur reste.

### W Mots

Tout ce que signale `word_check.py`, sauf un mot employé dans un autre sens (« un prix juste ») :

| À éviter | À la place |
|---|---|
| tiret cadratin | deux-points, virgule, parenthèses ou point |
| vraiment, véritable, honnêtement, en réalité | rien : dire le fait |
| simplement, juste, très, facilement, évidemment | rien : supprimer |
| etc., p. ex., c.-à-d. | comme, par exemple, c'est-à-dire |
| afin de, dans le but de | pour |
| un certain nombre de | quelques, plusieurs, ou le nombre |
| au niveau de, en termes de | sur, pour, ou nommer la chose |
| au sein de | dans |
| il est à noter que, il convient de | rien, ou l'action |
| impacter | toucher, changer |
| finaliser, optimiser | finir, accélérer ou réduire |
| crucial, incontournable | important, ou la raison |
| liste blanche, liste noire | liste d'autorisation, liste de blocage |

Signaler aussi un mot anglais qui a un équivalent courant (« feature » : fonction, « review » : relecture). Garder les termes que le lecteur emploie en anglais (« deck », « draft », « commit »).

## Résultat

Un bloc par phrase ou par puce signalée, dans l'ordre du texte :

```
**L12 · T2 Structure visible, T3 Preuves**
> L'import ne gère pas les cartes doubles, donc 12 decks ont perdu une carte ([ticket](...) [commentaire](...)).
La phrase contient deux faits ; des mots ajoutés portent le lien.
→ L'import ne gère pas les cartes doubles. [12 decks ont donc perdu une carte](...).
```

Finir par une ligne : `N remarques (T1 : a, T2 : b, T3 : c, T4 : d, T5 : e, C : f, B : g, W : h)`, ou `Aucune remarque.`

## Tests

`tests/samples/` contient des textes écrits par une IA ; `tests/expected/` liste ce que la relecture doit signaler dans chacun. `make -C ~/.claude/skills/writing-review-fr test` compare le contrôle des mots à son résultat approuvé.
