# Machine Learning for Demographic Analysis: Predicting Socioeconomic and Fertility Patterns in African Households

## Problematique
Quels facteurs demographiques, socioeconomiques et lies aux conditions de vie expliquent les
differences de fecondite et de mortalite infantile, et permettent de construire des profils de
menages en Cote d'Ivoire ?

## Source des donnees
**Enquete Demographique et de Sante (EDS/DHS) 2021 (DHS-8), Cote d'Ivoire**, DHS Program
(USAID/ICF), en partenariat avec l'Institut National de la Statistique.

- Portail : https://dhsprogram.com/data/
- Acces : inscription nominative + validation manuelle du DHS Program (delai ~5 jours ouvres),
  projet de recherche decrit et approuve.
- Fichiers utilises : Household Recode (HR, 14 766 menages), Individual Women's Recode
  (IR, 14 877 femmes 15-49 ans), Children's Recode (KR, 10 645 enfants), Men's Recode
  (MR, hommes 15-59 ans).

> ⚠️ **Conditions d'utilisation DHS** : les microdonnees individuelles ne doivent **jamais etre
> redistribuees**, ni directement ni via un outil/dashboard (clause explicite des conditions
> d'utilisation DHS). Ce depot ne contient donc **aucune microdonnee brute ni derivee au niveau
> individuel** - uniquement le code, la methodologie, et des resultats agreges (statistiques,
> graphiques, cartes). Voir `data/raw/README.md` pour la procedure d'obtention des donnees.

## Objectifs
1. Identifier les facteurs associes aux differences de fecondite entre menages/districts.
2. Construire des profils socioeconomiques de menages.
3. Explorer les facteurs associes au risque de mortalite infantile.
4. Distinguer explicitement le **quintile de richesse** (indice d'actifs relatif, construit par
   DHS) des indicateurs de fecondite et de mortalite - ce sont des concepts differents.
5. Cartographier les disparites entre districts (14 districts).

## Methodologie
1. **Construction du dataset** (`src/01_build_dataset.py`) : menages (HR), femmes (IR), enfants (KR).
2. **Segmentation des menages** (`src/02_clustering.py`) : K-Means + ACP sur electrification,
   source d'eau, taille du menage, quintile de richesse.
3. **Analyse de la fecondite** (`src/03_fertility_analysis.py`) : Random Forest + regression de
   Poisson ponderee du nombre d'enfants nes vivants.
4. **Mortalite infantile** (`src/04_child_mortality.py`) : classification du risque de deces
   avant 5 ans (district, milieu, instruction de la mere, quintile de richesse).
5. **Cartographie par district** (`src/05_mapping.py`) : fecondite et mortalite par district
   (14 districts DHS, fond de carte GADM niveau 1).

Toutes les analyses appliquent les **ponderations d'echantillonnage DHS** (`v005`/`hv005`).

## Resultats cles
- **Fecondite** : moyenne nationale 2,69 enfants/femme. Regression de Poisson (p<0,001 pour
  toutes les variables) : l'instruction (coef=-0,24) et la richesse (coef=-0,10) reduisent la
  fecondite ; l'age (+0,07) et le milieu rural (+0,08) l'augmentent. Random Forest : R²=0,60.
- **Mortalite infantile** : taux brut national 65,5 pour 1000 naissances. Classification
  (AUC=0,56) - performance modeste, attendue vu le nombre limite de predicteurs disponibles
  (evenement rare et multifactoriel ; le fichier Births Recode complet, non obtenu, aurait permis
  d'affiner avec plus de variables cliniques).
- **Segmentation des menages** : 2 groupes (K-Means) distingues par electrification, source d'eau
  et richesse.
- **Disparites entre districts tres marquees** :
  - Fecondite : Denguele 3,70 et Woroba 3,51 (Nord-Ouest) vs Abidjan 1,56 et Yamoussoukro 1,80.
  - Mortalite infantile : Woroba 105‰ et Denguele 99‰ vs Comoe 31‰ et Lagunes 34‰.
  - Les deux indicateurs convergent vers le meme clivage geographique Nord-Ouest/Sud-Est.

## Limites
- Fichiers Births Recode (BR) et Household Member Recode (PR) non obtenus (instabilite technique
  du portail de telechargement DHS) - la mortalite infantile est donc modelisee via le fichier
  Enfants (KR), avec un nombre de predicteurs plus restreint que prevu initialement.
- La classification de la mortalite infantile (AUC=0,56) doit etre lue comme exploratoire, pas
  comme un outil predictif robuste.

## Reproductibilite
```bash
pip install -r requirements.txt
python src/01_build_dataset.py
python src/02_clustering.py
python src/03_fertility_analysis.py
python src/04_child_mortality.py
python src/05_mapping.py
```

## Article complet
Voir [`ARTICLE.md`](ARTICLE.md) pour l'analyse narrative complete avec interpretation des
resultats et recommandations.

## Auteur
Media Marcel Bakayoko - Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation.

## Licence des donnees
Microdonnees EDS/DHS Cote d'Ivoire © DHS Program (USAID/ICF), acces sous licence de recherche
(inscription nominative, approbation par pays, non-redistribution des microdonnees).
