"""
05_mapping.py  -  Cartographie des disparités régionales de fécondité et mortalité infantile
(33 régions administratives de Côte d'Ivoire, réutilise le fond de carte GADM niveau 2).

Nécessite data/raw/gadm_civ2/gadm41_CIV_2.json (GADM 4.1, libre, https://gadm.org).

Sortie : reports/maps/fertility_by_region.png, reports/maps/mortality_by_region.png,
         reports/regional_demographic_disparities.csv
"""
import os
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
WOMEN_PATH = os.path.join(BASE, "data", "processed", "women_dataset.csv")
BIRTHS_PATH = os.path.join(BASE, "data", "processed", "births_dataset.csv")
GEO_PATH = os.path.join(BASE, "data", "raw", "gadm_civ2", "gadm41_CIV_2.json")
REPORT_DIR = os.path.join(BASE, "reports")
MAP_DIR = os.path.join(REPORT_DIR, "maps")
os.makedirs(MAP_DIR, exist_ok=True)

# Codes région DHS Côte d'Ivoire (hv024/v024)  -  à ajuster selon le dictionnaire de variables
# fourni avec les données (les codes DHS diffèrent potentiellement du découpage EHCVM/INS).
REGION_MAP_DHS = {}  # À compléter après réception des données (voir data-dictionary DHS)


def normalize(s):
    s = s.lower().strip().replace('é', 'e').replace('ô', 'o').replace('ê', 'e').replace("'", "")
    return re.sub(r'[^a-z0-9]', '', s)


def run():
    women = pd.read_csv(WOMEN_PATH)
    births = pd.read_csv(BIRTHS_PATH)

    fert_agg = women.groupby("region").apply(
        lambda g: pd.Series({
            "fecondite_moyenne": np.average(g["enfants_nes_vivants"], weights=g.get("weight", 1)),
            "n_femmes": len(g),
        }), include_groups=False
    ).reset_index()

    mort_agg = births.groupby("region").apply(
        lambda g: pd.Series({
            "taux_mortalite_5ans_pct": 100 * np.average(g["mortalite_5ans"], weights=g.get("poids_raw", 1)),
            "n_naissances": len(g),
        }), include_groups=False
    ).reset_index()

    agg = fert_agg.merge(mort_agg, on="region", how="outer")
    if REGION_MAP_DHS:
        agg["region_nom"] = agg["region"].map(REGION_MAP_DHS)
    agg.to_csv(os.path.join(REPORT_DIR, "regional_demographic_disparities.csv"), index=False)
    print(agg.to_string())

    # Cartographie (si fond de carte et noms de région disponibles)
    try:
        import geopandas as gpd
        if os.path.exists(GEO_PATH) and "region_nom" in agg.columns:
            gdf = gpd.read_file(GEO_PATH)
            gdf["norm"] = gdf["NAME_2"].apply(normalize)
            agg["norm"] = agg["region_nom"].apply(normalize)
            merged = gdf.merge(agg, on="norm", how="left")

            for col, label, cmap, fname in [
                ("fecondite_moyenne", "Nombre moyen d'enfants nés vivants", "PuBu", "fertility_by_region.png"),
                ("taux_mortalite_5ans_pct", "Taux de mortalité avant 5 ans (%)", "OrRd", "mortality_by_region.png"),
            ]:
                fig, ax = plt.subplots(figsize=(9, 9))
                merged.plot(column=col, cmap=cmap, legend=True, ax=ax, edgecolor="black", linewidth=0.5)
                ax.set_title(f"{label} par région  -  Côte d'Ivoire (EDS/DHS)")
                ax.axis("off")
                plt.tight_layout()
                plt.savefig(os.path.join(MAP_DIR, fname), dpi=200, bbox_inches="tight")
                plt.close()
            print("Cartes sauvegardées.")
        else:
            print("Fond de carte ou correspondance des régions DHS->GADM manquante  -  "
                  "compléter REGION_MAP_DHS après réception des données et du dictionnaire DHS.")
    except ImportError:
        print("geopandas non installé  -  tableau seul produit.")

    return agg


if __name__ == "__main__":
    run()
