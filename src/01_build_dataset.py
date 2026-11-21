"""
01_build_dataset.py
====================
Fusionne les recodes DHS Côte d'Ivoire (Household PR, Individual Women's IR, Births BR) en un
dataset ménage/femme prêt pour le clustering, l'analyse de fécondité et de mortalité infantile.

Entrées attendues dans data/raw/ (format Stata .dta ou SPSS .sav, noms standards DHS Recode) :
    CIPR7*FL.DTA (Household Recode), CIIR7*FL.DTA (Individual Women's Recode),
    CIBR7*FL.DTA (Births Recode)

Sortie : data/processed/household_dataset.csv, data/processed/women_dataset.csv

Variables DHS standards utilisées (noms génériques du dictionnaire DHS Recode VI) :
    hv001-hv005 : cluster, ménage, pondération (hv005/1000000)
    hv009 : taille du ménage
    hv025 : milieu de résidence (1=urbain, 2=rural)
    hv024 : région
    hv270 : indice de richesse (quintile)  -  wealth index DHS, NE PAS confondre avec fécondité/mortalité
    hv201/hv205 : source eau / type toilettes
    hv206 : électricité
    v012 : âge de la femme
    v106/v149 : niveau d'instruction
    v201 : nombre total d'enfants nés vivants (CEB)
    v301 : connaissance contraception
    v313 : utilisation méthode contraceptive actuelle
    v013 : groupe d'âge quinquennal
    b5 : enfant vivant/décédé (fichier BR, pour mortalité infantile)
    v005 : pondération individuelle (femmes)

IMPORTANT (fécondité/mortalité vs quintile de richesse) :
- La cible de fécondité est le nombre d'enfants nés vivants (v201) ou le taux de fécondité par
  groupe d'âge  -  jamais confondu avec le quintile de richesse (hv270/v190), qui est un indice
  RELATIF de patrimoine (ACP sur les biens du ménage), pas une mesure de fécondité ou de pauvreté
  monétaire.
- La cible de mortalité infantile est construite à partir du fichier Births Recode (b5, b7).
"""
import os
import pandas as pd
import numpy as np

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


def _find_file(prefix):
    """Trouve un fichier DHS Recode par préfixe (ex: 'CIPR') quel que soit le suffixe de version."""
    for f in os.listdir(RAW_DIR):
        if f.upper().startswith(prefix.upper()) and f.lower().endswith((".dta", ".sav")):
            return os.path.join(RAW_DIR, f)
    raise FileNotFoundError(
        f"Fichier DHS introuvable pour le préfixe '{prefix}' dans {RAW_DIR}. "
        f"Voir data/raw/README.md pour la procédure de téléchargement."
    )


def _read_recode(prefix):
    path = _find_file(prefix)
    print(f"Lecture {path}")
    if path.lower().endswith(".dta"):
        return pd.read_stata(path, convert_categoricals=False)
    return pd.read_spss(path)


def build_household():
    """Construit le dataset ménage (Household Recode, PR)."""
    pr = _read_recode("CIPR")

    cols_map = {
        "hv001": "cluster", "hv002": "menage_num", "hv005": "poids_raw",
        "hv009": "taille_menage", "hv024": "region", "hv025": "milieu",
        "hv270": "quintile_richesse", "hv201": "source_eau", "hv205": "type_toilettes",
        "hv206": "electricite",
    }
    present = {k: v for k, v in cols_map.items() if k in pr.columns}
    df = pr[list(present.keys())].rename(columns=present)
    if "poids_raw" in df.columns:
        df["hhweight"] = df["poids_raw"] / 1_000_000  # pondération DHS standard /1e6
    df["electricite"] = df.get("electricite", pd.Series(dtype=float)).apply(
        lambda x: 1 if x == 1 else 0
    )
    df["eau_amelioree"] = df.get("source_eau", pd.Series(dtype=float)).apply(
        lambda x: 1 if x in [10, 11, 12, 13, 20, 21, 30, 31, 41, 51] else 0
    )

    out_path = os.path.join(OUT_DIR, "household_dataset.csv")
    df.to_csv(out_path, index=False)
    print(f"Dataset ménage sauvegardé : {out_path} ({df.shape[0]} ménages)")
    return df


def build_women():
    """Construit le dataset femmes (Individual Women's Recode, IR)  -  fécondité."""
    ir = _read_recode("CIIR")

    cols_map = {
        "v001": "cluster", "v002": "menage_num", "v005": "poids_raw",
        "v012": "age", "v013": "groupe_age", "v024": "region", "v025": "milieu",
        "v106": "niveau_instruction", "v149": "niveau_instruction_detail",
        "v190": "quintile_richesse", "v201": "enfants_nes_vivants",
        "v301": "connaissance_contraception", "v313": "utilisation_contraception_actuelle",
        "v212": "age_premiere_naissance", "v511": "age_premiere_union",
    }
    present = {k: v for k, v in cols_map.items() if k in ir.columns}
    df = ir[list(present.keys())].rename(columns=present)
    if "poids_raw" in df.columns:
        df["weight"] = df["poids_raw"] / 1_000_000

    out_path = os.path.join(OUT_DIR, "women_dataset.csv")
    df.to_csv(out_path, index=False)
    print(f"Dataset femmes sauvegardé : {out_path} ({df.shape[0]} femmes)")
    return df


def build_births():
    """Construit le dataset naissances (Births Recode, BR)  -  mortalité infantile."""
    br = _read_recode("CIBR")

    cols_map = {
        "v001": "cluster", "v002": "menage_num", "v005": "poids_raw",
        "v012": "age_mere", "v024": "region", "v025": "milieu",
        "v106": "instruction_mere", "v190": "quintile_richesse",
        "b5": "enfant_vivant", "b7": "age_deces_mois",
    }
    present = {k: v for k, v in cols_map.items() if k in br.columns}
    df = br[list(present.keys())].rename(columns=present)
    if "enfant_vivant" in df.columns:
        # b5 : 0=mort, 1=vivant dans DHS Recode standard -> on crée un flag de mortalité
        df["deces"] = (df["enfant_vivant"] == 0).astype(int)
    if "age_deces_mois" in df.columns:
        df["mortalite_5ans"] = df["age_deces_mois"].apply(
            lambda x: 1 if pd.notna(x) and x < 60 else 0
        )

    out_path = os.path.join(OUT_DIR, "births_dataset.csv")
    df.to_csv(out_path, index=False)
    print(f"Dataset naissances sauvegardé : {out_path} ({df.shape[0]} naissances)")
    return df


if __name__ == "__main__":
    build_household()
    build_women()
    build_births()
