# DashboardProduction

Tableau de bord Streamlit de la production journalière d'OCP et de Marsa Maroc (tonnes), du 1er janvier au 22 décembre 2025.

## Description

- Page de connexion
- Filtres : période, mois, entreprise
- Cartes KPI
- Graphiques Plotly interactifs : évolution journalière, moyennes mensuelles, exemples annuels et segments
- Analyse du fichier : aperçu, types, valeurs manquantes, doublons, statistiques

Les graphiques de l'onglet « Annuel et segments » utilisent des valeurs d'exemple saisies dans `app.py`.

## Fichiers

- `app.py` : l'application
- `production_journalier.csv` : les données
- `requirements.txt` : les bibliothèques

## Installation (Windows, Python 3.12)

```
py -3.12 -m pip install -r requirements.txt
```

## Lancement

```
py -3.12 -m streamlit run app.py
```

## Déploiement sur Streamlit Community Cloud

1. Déposer les fichiers à la racine d'un dépôt GitHub.
2. Sur https://share.streamlit.io, créer une application et choisir le dépôt et `app.py`.
3. Dans les réglages avancés, choisir Python 3.12.

## Sécurité

La connexion est une démonstration : les identifiants sont écrits dans `app.py`.
Ne pas y mettre un mot de passe réellement utilisé ailleurs.
