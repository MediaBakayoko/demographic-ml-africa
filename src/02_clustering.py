"""
02_clustering.py  -  Segmentation socioéconomique des ménages (K-Means + PCA).

Construit une typologie de ménages à partir des conditions de vie (indépendante du wealth index
DHS natif, utilisée comme validation croisée méthodologique).

Sortie : data/processed/household_clusters.csv, reports/figures/pca_variance.png,
         reports/figures/elbow_silhouette.png, reports/cluster_profiles.csv
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

BASE = os.path.join(os.path.dirname(__file__), "..")
IN_PATH = os.path.join(BASE, "data", "processed", "menage_summary.csv")
OUT_DIR = os.path.join(BASE, "data", "processed")
FIG_DIR = os.path.join(BASE, "reports", "figures")
REPORT_DIR = os.path.join(BASE, "reports")
os.makedirs(FIG_DIR, exist_ok=True)

LIVING_VARS = ["electrifie", "source_eau", "taille_menage", "quintile_richesse"]


def run():
    df = pd.read_csv(IN_PATH)
    vars_present = [v for v in LIVING_VARS if v in df.columns]
    X = df[vars_present].apply(pd.to_numeric, errors="coerce").fillna(0)

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    n_comp = min(3, len(vars_present))
    pca = PCA(n_components=n_comp)
    scores = pca.fit_transform(Xs)

    explained = pca.explained_variance_ratio_
    plt.figure(figsize=(6, 4))
    plt.bar(range(1, n_comp + 1), explained * 100)
    plt.title("ACP  -  Variance expliquée (conditions de vie, EDS Côte d'Ivoire)")
    plt.xlabel("Composante"); plt.ylabel("% variance")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "pca_variance.png"), dpi=150)
    plt.close()

    # Choix du nombre de clusters
    k_range = range(2, 7)
    inertias, sils = [], []
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(scores)
        inertias.append(km.inertia_)
        sils.append(silhouette_score(scores, km.labels_))

    fig, ax1 = plt.subplots(figsize=(6, 4))
    ax1.plot(list(k_range), inertias, marker="o", color="tab:blue")
    ax1.set_xlabel("k"); ax1.set_ylabel("Inertie", color="tab:blue")
    ax2 = ax1.twinx()
    ax2.plot(list(k_range), sils, marker="s", color="tab:red")
    ax2.set_ylabel("Silhouette", color="tab:red")
    plt.title("Choix du nombre de clusters (ménages)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "elbow_silhouette.png"), dpi=150)
    plt.close()

    best_k = list(k_range)[int(np.argmax(sils))]
    km = KMeans(n_clusters=best_k, n_init=10, random_state=42).fit(scores)
    df["cluster"] = km.labels_
    df.to_csv(os.path.join(OUT_DIR, "household_clusters.csv"), index=False)

    profile_vars = [c for c in ["quintile_richesse", "region", "milieu", "electrifie",
                                 "source_eau", "taille_menage"] if c in df.columns]
    profiles = df.groupby("cluster")[profile_vars].mean()
    profiles["n_menages"] = df.groupby("cluster").size()
    profiles.to_csv(os.path.join(REPORT_DIR, "cluster_profiles.csv"))
    print(f"k retenu : {best_k}")
    print(profiles)
    return df, profiles


if __name__ == "__main__":
    run()
