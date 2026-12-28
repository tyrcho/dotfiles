# Nouvelles fonctions

## Taux de victoire par deck chaque semaine

### But
Le rapport note maintenant les decks chaque semaine. Chaque page suit la présentation convenue au deuxième essai. Le calcul compare les 7 derniers jours aux 4 semaines d'avant, signale une baisse de plus de 10 % en jaune et de plus de 20 % en rouge, et donne la liste des parties (par deck, sur la période) pour vérifier le chiffre — cela remplace l'ancienne ligne. Il gère aussi le cEDH. Les taux sont calculés par le serveur.

### Réalisation
- `render_page.py` : ajoute la ligne du taux. Nous reprenons simplement la fonction qui crée les liens afin de garder un seul endroit pour eux.
- `rates.py` : calcule les deux périodes. L'ancienne fonction oubliait le dernier jour, ce que nous avons vu mardi quand les chiffres semblaient faux.
