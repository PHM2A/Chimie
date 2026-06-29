# Analyse chromatographique — README

Ce script est une première version utilisable mais avec beaucoup de contrainte de dans la forme et le contenu des données d'entré, elle nécessitera de nombreuses améliorations.
But
----
Ce dépôt contient un script permettant de calculer les indices de rétentions de Kovats à partir de fichier de données d'analyses et de générer en sortie des rapport au format pdf et/ou csv 

Format attendu des fichiers
--------------------------
- Séparateur : le script détecte le séparateur, en cas d'échec de la detection virgule (,) est prise par défaut.
- Pas d'en-tête : les fichiers sont lus avec `header=None` et les colonnes sont nommées par le script.
- Encodage : souvent `ISO-8859-1` (latin-1) ou `ANSI`. Si vous rencontrez des problèmes d'encodage, essayez `encoding='ISO-8859-1'` ou `encoding='ANSI'` dans le script.

Colonnes attendues (ordre et noms)
---------------------------------
Le script donne les noms suivants aux 8 colonnes (exactement dans cet ordre) :

1. `Time`
2. `Height`
3. `Area`
4. `Area.1`
5. `Norm. Area`
6. ` BL`    (note: il y a un espace initial dans le nom)
7. `Area/Height`
8. `Component`

Exemple de ligne CSV (valeurs séparées par des virgules) :

```
1.234,100,2000,0,0.5,,0.25,#**1#
```

Remarques sur les fichiers "alcane" (fichier de calibrage)
-------------------------------------------------------
- Le fichier `alcane` doit contenir des lignes avec la colonne `Component` marquée d'un motif spécial (`#**`) le script filtre le script recupere la valeur (exemple: `#**C6/` -> c6 `#**C13` -> c13).

- La colonne `Time` du fichier `alcane` doit être convertible en nombre réel (exemple: `1.84` `5.3` `3` etc.).

Remarques sur les fichiers "data" (échantillons à analyser)
-------------------------------------------------------
- Le script actuel détecte le début des données mais supprime les 3 lignes de pied — adaptez cette ligne si votre fichier a un nombre différent de lignes de pied.
- La colonne `Time` du fichier `data` est convertie en numérique ; les valeurs non numériques deviennent `NaN`.


Suite :
- que j'adapte `main.py` pour détecter automatiquement les noms de colonnes si ils doivent êtres variables;
- que je rende le script paramétrable (arguments CLI) pour les chemins/encodages).
