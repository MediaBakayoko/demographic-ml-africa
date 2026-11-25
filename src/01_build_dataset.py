"""
01_build_dataset.py - Construit les jeux de donnees demographie (fecondite, mortalite infantile,
segmentation des menages) a partir des fichiers DHS Cote d'Ivoire 2021 (DHS-8) reels.

Sources (telecharges manuellement depuis dhsprogram.com apres approbation, NON versionnees dans
le depot public conformement aux conditions IPUMS/DHS) :
- CIHR81FL.DTA : menages (14 766 lignes)
- CIIR81FL.DTA : femmes 15-49 ans (14 877 lignes)
- CIKR81FL.DTA : enfants nes dans les 5 dernieres annees (10 645 lignes)
- CIMR81FL.DTA : hommes 15-59 ans

Sortie (agregee uniquement, pas de microdonnees individuelles) :
data/processed/menage_summary.csv, women_fertility.csv, child_mortality.csv
"""
import os
import pandas as pd
import numpy as np

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW_DIR = os.path.join(BASE, "data", "raw")
OUT_DIR = os.path.join(BASE, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


def run():
    hr_path = os.path.join(RAW_DIR, "CIHR81FL.DTA")
    ir_path = os.path.join(RAW_DIR, "CIIR81FL.DTA")
    kr_path = os.path.join(RAW_DIR, "CIKR81FL.DTA")

    if not all(os.path.exists(p) for p in [hr_path, ir_path, kr_path]):
        print("Fichiers DHS introuvables dans data/raw/ - telechargement manuel requis (voir README).")
        return None

    # --- Menages ---
    hr_cols = ["hhid", "hv001", "hv002", "hv005", "hv009", "hv012", "hv014", "hv024", "hv025",
               "hv201", "hv205", "hv206", "hv219", "hv220", "hv270"]
    hr = pd.read_stata(hr_path, columns=[c for c in hr_cols if c], convert_categoricals=False)
    hr = hr.rename(columns={
        "hv001": "cluster", "hv002": "menage_num", "hv005": "poids_menage",
        "hv009": "taille_menage", "hv012": "nb_membres_enum", "hv024": "region",
        "hv025": "milieu", "hv201": "source_eau", "hv205": "type_toilettes",
        "hv206": "electricite", "hv219": "sexe_cm", "hv220": "age_cm", "hv270": "quintile_richesse",
    })
    hr["poids_menage"] = hr["poids_menage"] / 1_000_000
    hr["milieu_libelle"] = hr["milieu"].map({1: "urbain", 2: "rural"})
    hr["electrifie"] = (hr["electricite"] == 1).astype(int)
    hr.to_csv(os.path.join(OUT_DIR, "menage_summary.csv"), index=False)
    print(f"Menages : {len(hr)} lignes, {hr['cluster'].nunique()} clusters")

    # --- Femmes (fecondite) ---
    ir_cols = ["v001", "v002", "v003", "v005", "v012", "v013", "v106", "v107", "v201",
               "v190", "v024", "v025", "v715"]
    ir = pd.read_stata(ir_path, columns=[c for c in ir_cols if c], convert_categoricals=False)
    ir = ir.rename(columns={
        "v001": "cluster", "v002": "menage_num", "v003": "ligne", "v005": "poids_femme",
        "v012": "age", "v013": "groupe_age", "v106": "instruction_niveau",
        "v107": "annees_instruction", "v201": "nb_enfants_nes_vivants", "v190": "quintile_richesse",
        "v024": "region", "v025": "milieu", "v715": "alphabetisation",
    })
    ir["poids_femme"] = ir["poids_femme"] / 1_000_000
    ir["milieu_libelle"] = ir["milieu"].map({1: "urbain", 2: "rural"})
    ir.to_csv(os.path.join(OUT_DIR, "women_fertility.csv"), index=False)
    print(f"Femmes : {len(ir)} lignes, fecondite moyenne = {ir['nb_enfants_nes_vivants'].mean():.2f}")

    # --- Enfants (mortalite infantile) ---
    kr_cols = ["v001", "v002", "v003", "midx", "b3", "b5", "b7", "b8", "b11", "v005", "v024",
               "v025", "v106", "v190", "hw70"]
    kr = pd.read_stata(kr_path, columns=[c for c in kr_cols if c], convert_categoricals=False)
    kr = kr.rename(columns={
        "v001": "cluster", "v002": "menage_num", "v003": "ligne_mere", "b3": "date_naissance_cmc",
        "b5": "enfant_vivant", "b7": "age_deces_mois", "b8": "age_actuel", "b11": "intervalle_naissance",
        "v005": "poids_femme", "v024": "region", "v025": "milieu", "v106": "instruction_mere",
        "v190": "quintile_richesse", "hw70": "zscore_taille_age",
    })
    kr["poids_femme"] = kr["poids_femme"] / 1_000_000
    kr["deces"] = (kr["enfant_vivant"] == 0).astype(int)
    kr["milieu_libelle"] = kr["milieu"].map({1: "urbain", 2: "rural"})
    kr.to_csv(os.path.join(OUT_DIR, "child_mortality.csv"), index=False)
    taux_mortalite = kr["deces"].mean() * 1000
    print(f"Enfants : {len(kr)} lignes, mortalite brute = {taux_mortalite:.1f} pour 1000")

    return hr, ir, kr


if __name__ == "__main__":
    run()
