"""
03_fertility_analysis.py  -  Analyse des facteurs explicatifs de la fécondité.

Modélise le nombre d'enfants nés vivants (v201) en fonction de l'âge, du niveau d'instruction,
du milieu de résidence, de l'utilisation de la contraception, via Random Forest (feature
importance) et régression de Poisson pondérée (interprétation des coefficients).

Sortie : reports/fertility_feature_importance.png, reports/fertility_regression_summary.txt
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

BASE = os.path.join(os.path.dirname(__file__), "..")
IN_PATH = os.path.join(BASE, "data", "processed", "women_dataset.csv")
REPORT_DIR = os.path.join(BASE, "reports")
FIG_DIR = os.path.join(REPORT_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

FEATURES = ["age", "niveau_instruction", "milieu", "region",
            "utilisation_contraception_actuelle", "age_premiere_union", "quintile_richesse"]
TARGET = "enfants_nes_vivants"


def run():
    df = pd.read_csv(IN_PATH).dropna(subset=[TARGET])
    feats = [f for f in FEATURES if f in df.columns]
    X = df[feats].apply(pd.to_numeric, errors="coerce")
    X = X.fillna(X.median())
    y = df[TARGET]
    w = df["weight"] if "weight" in df.columns else np.ones(len(df))

    # Random Forest
    X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
        X, y, w, test_size=0.25, random_state=42
    )
    rf = RandomForestRegressor(n_estimators=300, max_depth=10, random_state=42)
    rf.fit(X_train, y_train, sample_weight=w_train)
    pred = rf.predict(X_test)
    r2 = r2_score(y_test, pred, sample_weight=w_test)
    mae = mean_absolute_error(y_test, pred, sample_weight=w_test)
    print(f"Random Forest  -  R²={r2:.3f}, MAE={mae:.2f} enfants")

    importances = pd.Series(rf.feature_importances_, index=feats).sort_values(ascending=False)
    plt.figure(figsize=(7, 5))
    importances.plot(kind="barh", color="teal")
    plt.gca().invert_yaxis()
    plt.title("Variables explicatives de la fécondité (Random Forest)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fertility_feature_importance.png"), dpi=150)
    plt.close()

    # Régression de Poisson pondérée (interprétation des coefficients)
    Xc = sm.add_constant(X)
    model = sm.GLM(y, Xc, family=sm.families.Poisson(), freq_weights=w).fit()
    with open(os.path.join(REPORT_DIR, "fertility_regression_summary.txt"), "w", encoding="utf-8") as f:
        f.write(f"Random Forest: R²={r2:.3f}, MAE={mae:.2f} enfants\n\n")
        f.write("Top variables explicatives (Random Forest):\n")
        f.write(importances.to_string())
        f.write("\n\n=== Régression de Poisson pondérée (nb enfants nés vivants) ===\n\n")
        f.write(str(model.summary()))

    print(model.summary())
    return rf, model, importances


if __name__ == "__main__":
    run()
