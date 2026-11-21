# Machine Learning for Demographic Analysis: Predicting Socioeconomic and Fertility Patterns in African Households

## Problématique
Quels facteurs démographiques, socioéconomiques et liés aux conditions de vie expliquent les
différences de fécondité et permettent de construire des profils de ménages en Côte d'Ivoire ?

## Source des données
**Enquête Démographique et de Santé (EDS/DHS)  -  Côte d'Ivoire**, DHS Program (USAID/ICF),
en partenariat avec l'Institut National de la Statistique.

- Portail : https://dhsprogram.com/data/
- Accès : inscription nominative + validation manuelle du DHS Program (délai variable, plusieurs
  jours ouvrés), projet de recherche décrit et approuvé pays par pays.
- Fichiers typiques utilisés : Household Recode (PR), Individual Women's Recode (IR),
  Births Recode (BR), Men's Recode (MR) si disponible.

> ⚠️ **Conditions d'utilisation DHS** : les microdonnées individuelles ne doivent **jamais être
> redistribuées**, ni directement ni via un outil/dashboard (clause explicite des conditions
> d'utilisation DHS). Ce dépôt ne contient donc **aucune microdonnée brute ni dérivée au niveau
> individuel**  -  uniquement le code, la méthodologie, et des résultats agrégés (statistiques,
> graphiques, cartes). Voir `data/raw/README.md` pour la procédure d'obtention des données.

## Objectifs
1. Identifier les facteurs associés aux différences de fécondité entre ménages/régions.
2. Construire des profils socioéconomiques de ménages (richesse, éducation, conditions de vie).
3. Explorer les facteurs associés au risque de mortalité infantile/juvénile.
4. Distinguer explicitement le **quintile de richesse** (indice d'actifs relatif, construit par
   DHS via ACP sur les biens du ménage) des indicateurs de fécondité et de mortalité  -  ce sont
   des concepts différents qui ne doivent pas être confondus dans l'interprétation.

## Méthodologie
1. **Fusion des recodes DHS** (`src/01_build_dataset.py`) : ménage (PR) + femmes (IR) + naissances
   (BR), au niveau ménage/femme selon l'analyse.
2. **ACP / Segmentation** (`src/02_clustering.py`) : K-Means sur les caractéristiques
   socioéconomiques pour construire une typologie de ménages (indépendamment du wealth index DHS
   natif, à titre de validation croisée méthodologique).
3. **Analyse de la fécondité** (`src/03_fertility_analysis.py`) : régression (Random Forest +
   régression de Poisson/binomiale négative) du nombre d'enfants nés vivants en fonction de
   l'éducation, du milieu de résidence, de l'âge au premier mariage, de l'utilisation de la
   contraception.
4. **Mortalité infantile** (`src/04_child_mortality.py`) : classification du risque de mortalité
   avant 5 ans en fonction des caractéristiques maternelles et du ménage.
5. **Cartographie régionale** (`src/05_mapping.py`) : disparités régionales de fécondité et de
   mortalité infantile.

Toutes les analyses appliquent les **pondérations d'échantillonnage DHS** (`v005`/`wt`) pour rester
représentatives de la population.

## Résultats produits (`reports/`)
- Typologie des ménages (clusters).
- Facteurs explicatifs de la fécondité (importance des variables, coefficients).
- Facteurs associés au risque de mortalité infantile.
- Carte des disparités régionales (fécondité, mortalité).
- Recommandations pour les politiques de santé reproductive et de planification familiale.

## Reproductibilité
```bash
pip install -r requirements.txt
python src/01_build_dataset.py
python src/02_clustering.py
python src/03_fertility_analysis.py
python src/04_child_mortality.py
python src/05_mapping.py
```

## Article complet
Voir [`ARTICLE.md`](ARTICLE.md) pour l'analyse narrative complète avec interprétation des
résultats et recommandations.

## Auteur
Média Marcel Bakayoko  -  Expert géomatique / données géospatiales & agricoles / GeoAI / Suivi-Évaluation.

## Licence des données
Microdonnées EDS/DHS Côte d'Ivoire © DHS Program (USAID/ICF), accès sous licence de recherche
(inscription nominative, approbation par pays, non-redistribution des microdonnées).
