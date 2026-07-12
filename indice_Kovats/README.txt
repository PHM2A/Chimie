# Analyse chromatographique — README

But
----
Ce script Python est une application de bureau graphique conçue pour automatiser l'analyse et le reporting de données chromatographiques en utilisant un fichier de référence d'alcanes. Il calcule un "indice" normalisé pour chaque échantillon par rapport à des marqueurs spécifiques (les alcanes) et génère des rapports détaillés au format PDF et CSV.

Format attendu des fichiers
--------------------------
- Séparateur : virgule (,).
- Pas d'en-tête : les fichiers sont lus avec `header=None` et les colonnes sont nommées par le script.
- Encodage : souvent `ISO-8859-1` (latin-1) ou `ANSI`. Si vous rencontrez des problèmes d'encodage, essayez `encoding='ISO-8859-1'` ou `encoding='ANSI'` dans `main.py`.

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
- Le fichier `alcane` doit contenir des lignes avec la colonne `Component` marquée d'un motif spécial (`#**`) le script filtre le script recupere la valeur entre le motif et le dernier carractère (exemple: `#**C6/` -> c6 `#**C13#` -> c13).

- La colonne `Time` du fichier `alcane` doit être convertible en `float` (en nombre réel) (le script convertit `alcane.Time = alcane.Time.astype(float)`).

Remarques sur les fichiers "data" (échantillons à analyser)
-------------------------------------------------------
- Le script actuel effectue `data = data[4:-3]` pour supprimer 4 lignes d'entête et 3 lignes de pied — adaptez cette ligne si votre fichier a un nombre différent de lignes d'entête/pied.
- La colonne `Time` du fichier `data` est convertie en numérique via `pd.to_numeric(..., errors='coerce')` ; les valeurs non numériques deviennent `NaN`.

prérequis / dépendences
----------------

Avant d'exécuter ce programme, vous devez avoir installé Python (recommandé 3.8+) et toutes les bibliothèques nécessaires listées ci-dessous :
```bash:
pip install pandas openpyxl reportlab pillow tk regex numpy
```

Contact / suite
----------------
Dites-moi si vous voulez :
- que j'adapte pour détecter automatiquement les lignes d'entête/pied ;
- que j'améliore l'extraction du numéro dans `Component` (par regex) ;
- que je rende le script paramétrable (arguments CLI) pour les chemins/encodages.


Utilisation du Programme (Guide Pas à Pas)
1. Lancement
Exécutez le fichier calcul_indice.py. Une fenêtre d'application graphique ("Sélection de fichiers") va apparaître.

2. Préparation des Fichiers
Vous devez préparer trois éléments :

    - Fichier Alcane (Référence) : Ce fichier est obligatoire. Il contient les données de référence (les marqueurs alcanes) utilisées pour le calcul de l'indice normalisé.
    - Fichiers d'Entrée : Tous les fichiers sources contenant les chromatogrammes des échantillons à analyser.
    - Dossier de Sauvegarde : Un répertoire où tous les résultats (CSV et PDF) seront enregistrés.
3. Interface Graphique (Workflow)
Sélection du Fichier Alcane : Cliquez sur "Parcourir" pour charger le fichier contenant vos données de référence alcanes.
Ajout des Fichiers d'Entrée : Cliquez sur "Ajouter fichiers" pour sélectionner tous les échantillons à traiter. Vous pouvez ajouter plusieurs fichiers.
Sélection du Dossier de Sauvegarde : Choisissez l'emplacement où les rapports générés seront placés.
Configuration des Sorties : Laissez cochés :
    - Générer Fichiers CSV (Si vous avez besoin d'une base de données brutes).
    - Générer rapports PDF (Le format principal, contenant l'analyse statistique complète).
Démarrage du Traitement : Cliquez sur le bouton "Traiter les fichiers".
4. Résultat et Interprétation des Sorties
Après un traitement réussi, vous recevrez une boîte de dialogue de confirmation. Dans votre dossier de sauvegarde, vous trouverez :

Des fichiers CSV (indice_nom_fichier.csv) : Contenant l'ensemble des données brutes de l'échantillon avec la nouvelle colonne indice ajoutée.
Des rapports PDF (indice_nom_fichier.pdf) : Le rapport analytique principal. Chaque rapport comprend :
Un en-tête identifiant le type d'analyse (Polarité, etc.).
Les statistiques descriptives des indices calculés pour l'échantillon, permettant une vue d'ensemble rapide de la performance globale.

