"""
05_mapping.py - Cartographie des disparites regionales de fecondite et mortalite infantile
(14 regions/districts DHS Cote d'Ivoire 2021, fond de carte GADM niveau 1).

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
WOMEN_PATH = os.path.join(BASE, "data", "processed", "women_fertility.csv")
CHILD_PATH = os.path.join(BASE, "data", "processed", "child_mortality.csv")
REPORT_DIR = os.path.join(BASE, "reports")
MAP_DIR = os.path.join(REPORT_DIR, "maps")
os.makedirs(MAP_DIR, exist_ok=True)

# Codes region DHS Cote d'Ivoire 2021 (v024/hv024), extraits des value labels du fichier IR
REGION_MAP_DHS = {
    1: "abidjan", 2: "yamoussoukro", 3: "bas sassandra", 4: "comoe", 5: "denguele",
    6: "goh-djiboua", 7: "lacs", 8: "lagunes", 9: "montagnes", 10: "sassandra-marahoue",
    11: "savanes", 12: "vallee du bandama", 13: "woroba", 14: "zanzan",
}


def normalize(s):
    s = str(s).lower().strip().replace('é', 'e').replace('ô', 'o').replace('ê', 'e').replace("'", "")
    s = s.replace('-', ' ')
    return re.sub(r'[^a-z0-9]', '', s)


def run():
    women = pd.read_csv(WOMEN_PATH)
    child = pd.read_csv(CHILD_PATH)

    fert_agg = women.groupby("region").apply(
        lambda g: pd.Series({
            "fecondite_moyenne": np.average(g["nb_enfants_nes_vivants"], weights=g["poids_femme"]),
            "n_femmes": len(g),
        }), include_groups=False
    ).reset_index()

    mort_agg = child.groupby("region").apply(
        lambda g: pd.Series({
            "taux_mortalite_pour1000": 1000 * np.average(g["deces"], weights=g["poids_femme"]),
            "n_enfants": len(g),
        }), include_groups=False
    ).reset_index()

    agg = fert_agg.merge(mort_agg, on="region", how="outer")
    agg["region_nom"] = agg["region"].map(REGION_MAP_DHS)
    agg.to_csv(os.path.join(REPORT_DIR, "regional_demographic_disparities.csv"), index=False)
    print(agg.sort_values("fecondite_moyenne", ascending=False).to_string())

    try:
        import geopandas as gpd
        geo_path = os.path.join(BASE, "data", "raw", "gadm_civ1", "gadm41_CIV_1.json")
        civ = gpd.read_file(geo_path)
        civ["norm"] = civ["NAME_1"].apply(normalize)
        agg["norm"] = agg["region_nom"].apply(normalize)
        merged = civ.merge(agg, on="norm", how="left")
        print(f"\nRegions GADM trouvees : {civ['NAME_1'].tolist()}")
        print(f"Correspondances reussies : {merged['region'].notna().sum()}/{len(agg)}")

        for col, label, cmap, fname in [
            ("fecondite_moyenne", "Nombre moyen d'enfants nes vivants", "PuBu", "fertility_by_region.png"),
            ("taux_mortalite_pour1000", "Mortalite infantile (pour 1000 naissances)", "OrRd", "mortality_by_region.png"),
        ]:
            fig, ax = plt.subplots(figsize=(11, 11))
            merged.plot(column=col, cmap=cmap, legend=True, ax=ax, edgecolor="black", linewidth=0.5,
                        missing_kwds={"color": "lightgrey"},
                        legend_kwds={"label": label, "shrink": 0.6})
            for _, row in merged.iterrows():
                if pd.notna(row.get(col)) and row.geometry is not None:
                    c = row.geometry.representative_point()
                    val_fmt = f"{row[col]:.2f}" if col == "fecondite_moyenne" else f"{row[col]:.0f}"
                    ax.annotate(f"{row['NAME_1']}\n{val_fmt}",
                                (c.x, c.y), fontsize=7, fontweight="bold", ha="center", va="center",
                                color="black",
                                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8))
            ax.set_title(f"{label} par district. Cote d'Ivoire 2021 (EDS/DHS)")
            ax.axis("off")
            plt.tight_layout()
            plt.savefig(os.path.join(MAP_DIR, fname), dpi=200, bbox_inches="tight")
            plt.close()
        print("Cartes sauvegardees.")
    except Exception as e:
        print(f"Carte non generee ({e}) - tableau seul disponible.")

    return agg


if __name__ == "__main__":
    run()
