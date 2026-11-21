# Machine Learning for Demographic Analysis: Predicting Socioeconomic and Fertility Patterns in African Households

*Média Marcel Bakayoko  -  Expert géomatique / données géospatiales & agricoles / GeoAI / Suivi-Évaluation*

## Statut du projet
⏳ **En attente d'approbation d'accès aux données.** La demande d'accès aux microdonnées EDS/DHS
Côte d'Ivoire a été soumise au DHS Program (validation manuelle requise par leur processus,
contrairement à l'accès instantané de la Banque Mondiale). Ce dépôt contient d'ores et déjà
l'intégralité du pipeline méthodologique, prêt à s'exécuter dès réception des données approuvées.

## Le problème
Les enquêtes démographiques et de santé (EDS/DHS) sont la source de référence pour comprendre les
dynamiques de fécondité, de mortalité infantile et les profils socioéconomiques des ménages en
Afrique subsaharienne. Ce projet applique des méthodes de Machine Learning à l'EDS Côte d'Ivoire
pour répondre à trois questions :
1. Quels facteurs expliquent les différences de fécondité entre ménages et régions ?
2. Peut-on identifier des profils socioéconomiques de ménages à partir de leurs conditions de vie ?
3. Quels facteurs sont associés au risque de mortalité infantile/juvénile (avant 5 ans) ?

## Précision méthodologique : quintile de richesse ≠ fécondité ≠ mortalité
Le DHS Program calcule un **indice de richesse** (wealth index, variable `hv270`/`v190`) par ACP
sur les biens du ménage, classé en 5 quintiles relatifs. Ce n'est **ni une mesure de fécondité ni
une mesure de mortalité**  -  c'est un indicateur de patrimoine relatif à l'échantillon. Dans ce
projet, chaque cible (nombre d'enfants nés vivants, statut de survie à 5 ans) est traitée comme
une variable distincte ; le quintile de richesse n'intervient que comme variable explicative
parmi d'autres, jamais comme proxy direct des phénomènes démographiques étudiés.

## Méthodologie (voir `README.md` pour le détail des scripts)
1. Fusion des recodes DHS (Household, Individual Women's, Births).
2. Segmentation socioéconomique des ménages (ACP + K-Means), indépendante du wealth index DHS natif.
3. Analyse des facteurs de fécondité (Random Forest + régression de Poisson pondérée).
4. Classification du risque de mortalité infantile (Random Forest, AUC/ROC).
5. Cartographie régionale des disparités.

## Résultats
*(à compléter une fois les données approuvées et le pipeline exécuté  -  ce document sera mis à jour
avec les chiffres réels, cartes et interprétations.)*

## Limites anticipées
- Délai d'approbation DHS pouvant retarder la publication des résultats réels.
- Les enquêtes DHS Côte d'Ivoire datent de plusieurs années (vérifier le millésime exact une fois
  les données reçues)  -  les tendances de fécondité évoluent, les résultats doivent être resitués
  dans leur contexte temporel.
- Les variables de richesse/éducation sont auto-déclarées et peuvent comporter des biais de
  déclaration propres aux enquêtes de santé.

---
*Source des données : The DHS Program (USAID), enquêtes EDS/DHS Côte d'Ivoire.*
