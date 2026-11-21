"""
04_child_mortality.py  -  Classification du risque de mortalité infantile/juvénile (avant 5 ans).

Utilise le fichier Births Recode (BR) pour modéliser le risque de décès avant 5 ans en fonction
des caractéristiques maternelles, du ménage et de la région.

Sortie : reports/child_mortality_report.txt, reports/figures/child_mortality_importance.png,
         reports/figures/child_mortality_roc.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, roc_curve, classification_report

BASE = os.path.join(os.path.dirname(__file__), "..")
IN_PATH = os.path.join(BASE, "data", "processed", "births_dataset.csv")
REPORT_DIR = os.path.join(BASE, "reports")
FIG_DIR = os.path.join(REPORT_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

FEATURES = ["age_mere", "region", "milieu", "instruction_mere", "quintile_richesse"]
TARGET = "mortalite_5ans"


def run():
    df = pd.read_csv(IN_PATH).dropna(subset=[TARGET])
    feats = [f for f in FEATURES if f in df.columns]
    X = df[feats].apply(pd.to_numeric, errors="coerce")
    X = X.fillna(X.median())
    y = df[TARGET].astype(int)
    w = df["poids_raw"] / 1_000_000 if "poids_raw" in df.columns else np.ones(len(df))

    X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
        X, y, w, test_size=0.25, stratify=y, random_state=42
    )
    model = RandomForestClassifier(n_estimators=300, max_depth=8, class_weight="balanced", random_state=42)
    model.fit(X_train, y_train, sample_weight=w_train)
    proba = model.predict_proba(X_test)[:, 1]
    pred = model.predict(X_test)

    auc = roc_auc_score(y_test, proba, sample_weight=w_test)
    print(f"AUC = {auc:.3f}")
    print(classification_report(y_test, pred, sample_weight=w_test))

    fpr, tpr, _ = roc_curve(y_test, proba, sample_weight=w_test)
    plt.figure(figsize=(6, 6))
    plt.plot(fpr, tpr, label=f"Random Forest (AUC={auc:.3f})")
    plt.plot([0, 1], [0, 1], "k--")
    plt.xlabel("Taux de faux positifs"); plt.ylabel("Taux de vrais positifs")
    plt.title("Courbe ROC  -  mortalité avant 5 ans")
    plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "child_mortality_roc.png"), dpi=150)
    plt.close()

    importances = pd.Series(model.feature_importances_, index=feats).sort_values(ascending=False)
    plt.figure(figsize=(7, 5))
    importances.plot(kind="barh", color="darkred")
    plt.gca().invert_yaxis()
    plt.title("Facteurs associés au risque de mortalité infantile")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "child_mortality_importance.png"), dpi=150)
    plt.close()

    with open(os.path.join(REPORT_DIR, "child_mortality_report.txt"), "w", encoding="utf-8") as f:
        f.write(f"AUC = {auc:.3f}\n\n")
        f.write(classification_report(y_test, pred, sample_weight=w_test))
        f.write("\n\nVariables les plus associées au risque:\n")
        f.write(importances.to_string())

    return model, importances


if __name__ == "__main__":
    run()
