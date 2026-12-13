# Machine Learning for Demographic Analysis: Predicting Socioeconomic and Fertility Patterns in African Households

*Media Marcel Bakayoko - Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation*

## Le probleme

Les enquetes demographiques et de sante (EDS/DHS) sont la source de reference pour comprendre les
dynamiques de fecondite, de mortalite infantile et les profils socioeconomiques des menages en
Afrique subsaharienne. Ce projet applique des methodes de Machine Learning a l'EDS Cote d'Ivoire
2021 (DHS-8) pour repondre a trois questions :
1. Quels facteurs expliquent les differences de fecondite entre menages et districts ?
2. Peut-on identifier des profils socioeconomiques de menages a partir de leurs conditions de vie ?
3. Quels facteurs sont associes au risque de mortalite infantile (avant 5 ans) ?

## Les donnees

14 766 menages, 14 877 femmes de 15 a 49 ans, 10 645 enfants nes dans les 5 dernieres annees,
couvrant les 14 districts administratives de Cote d'Ivoire. Enquete nationale representative,
ponderations d'echantillonnage appliquees dans toutes les analyses.

## Precision methodologique : quintile de richesse different de fecondite et de mortalite

Le DHS Program calcule un **indice de richesse** (wealth index, variable `hv270`/`v190`) par ACP
sur les biens du menage, classe en 5 quintiles relatifs. Ce n'est **ni une mesure de fecondite ni
une mesure de mortalite** - c'est un indicateur de patrimoine relatif a l'echantillon. Dans ce
projet, chaque cible (nombre d'enfants nes vivants, statut de survie a 5 ans) est traitee comme
une variable distincte ; le quintile de richesse n'intervient que comme variable explicative
parmi d'autres.

## Peut-on expliquer la fecondite ?

![Importance des variables - fecondite](reports/figures/fertility_feature_importance.png)

Le modele Random Forest atteint un R² de 0,60 pour predire le nombre d'enfants nes vivants d'une
femme. La regression de Poisson ponderee confirme des effets tous significatifs a p<0,001 :
- **Age** : +0,066 (effet mecanique attendu, l'exposition au risque de grossesse augmente avec l'age)
- **Instruction** : -0,243 (chaque niveau d'instruction supplementaire reduit significativement la fecondite)
- **Quintile de richesse** : -0,103 (effet negatif net, independant de l'instruction)
- **Milieu rural** : +0,080 (fecondite plus elevee en zone rurale qu'urbaine)
- **Alphabetisation** : +0,004 (effet marginal positif une fois l'instruction formelle controlee)

Ces resultats confirment le mecanisme classique de la transition demographique : l'acces a
l'education et aux ressources economiques des femmes est le levier le plus puissant de reduction
de la fecondite, davantage que la seule urbanisation.

## Peut-on predire le risque de mortalite infantile ?

![Courbe ROC mortalite](reports/figures/child_mortality_roc.png)

La classification du risque de deces avant 5 ans (district, milieu, instruction de la mere,
quintile de richesse) atteint une AUC de 0,56 - performance modeste. C'est un resultat honnete :
la mortalite infantile est un evenement rare (6,5% des enfants dans cet echantillon) et
multifactoriel, difficile a predire avec seulement 4 variables socio-demographiques. Les fichiers
Births Recode et Household Member Recode, qui auraient permis d'ajouter des variables cliniques
(poids de naissance, intervalle entre naissances, acces aux soins prenataux), n'ont pas pu etre
obtenus lors de cette collecte (instabilite technique du portail DHS) - une limite methodologique
assumee plutot que masquee.

## Deux profils de menages

Le clustering K-Means (electrification, source d'eau, taille du menage, quintile de richesse)
fait emerger 2 groupes nets :
- **Groupe majoritaire (10 171 menages)** : quintile de richesse moyen 3,45, taille moyenne 4,60 personnes.
- **Groupe minoritaire (4 595 menages)** : quintile de richesse moyen 1,34, taille moyenne 4,70 personnes.

## Disparites entre districts : un clivage Nord-Ouest / Sud-Est

![Carte fecondite](reports/maps/fertility_by_region.png)

![Carte mortalite](reports/maps/mortality_by_region.png)

Les deux cartes convergent vers le meme clivage geographique :
- **Fecondite la plus elevee** : Denguele (3,70 enfants/femme), Woroba (3,51) - districts du Nord-Ouest.
- **Fecondite la plus faible** : Abidjan (1,56), Yamoussoukro (1,80) - poles urbains.
- **Mortalite infantile la plus elevee** : Woroba (105 pour 1000), Denguele (99 pour 1000).
- **Mortalite infantile la plus faible** : Comoe (31 pour 1000), Lagunes (34 pour 1000).

Le Nord-Ouest du pays (Denguele, Woroba) cumule a la fois la fecondite la plus elevee et la
mortalite infantile la plus elevee - un double signal de vulnerabilite demographique qui appelle
un ciblage prioritaire des politiques de sante reproductive et de planification familiale dans
ces districts.

## Recommandations

1. **Cibler les programmes d'education des filles et de planification familiale sur le
   Nord-Ouest** (Denguele, Woroba, Montagnes) ou la fecondite et la mortalite infantile sont
   simultanement les plus elevees.
2. **Renforcer l'acces aux soins de sante maternelle et infantile** dans ces memes districts,
   la mortalite y etant pres de 3 fois superieure a celle du Sud (Comoe, Lagunes).
3. **Ne pas confondre richesse et fecondite dans le ciblage** : le quintile de richesse a un effet
   propre (-0,10) mais l'instruction a un effet plus de deux fois superieur (-0,24) - investir
   dans l'education reste le levier le plus efficace, independamment du niveau de revenu.

## Limites

- Fichiers Births Recode (BR) et Household Member Recode (PR) non obtenus - la mortalite
  infantile est modelisee avec un nombre de predicteurs plus restreint que l'ideal
  methodologique initial, limitant l'AUC a 0,56 (exploratoire, pas predictif).
- Donnees transversales (2021) - pas d'analyse de tendance temporelle dans cette version.
- Variables d'instruction et de richesse auto-declarees, biais de declaration possibles.

---
*Source des donnees : The DHS Program (USAID/ICF), Enquete Demographique et de Sante Cote
d'Ivoire 2021 (DHS-8). Licence : usage academique/recherche, redistribution des microdonnees
interdite.*
