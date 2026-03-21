"""
HireReady — ATS Model Training Script
Run once:   python -m utils.train_model
            (or)  python utils/train_model.py

Trains a GradientBoostingRegressor on AI_Resume_Screening.csv
and saves the model to utils/ats_model.pkl
"""

import os
import sys
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder


# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH  = os.path.join(BASE_DIR, "datasets", "AI_Resume_Screening.csv")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ats_model.pkl")


# ─── Education encoder ────────────────────────────────────────────────────────
EDUCATION_MAP = {
    "phd": 4,
    "m.tech": 3,
    "mba": 3,
    "m.sc": 3,
    "masters": 3,
    "b.tech": 2,
    "b.sc": 2,
    "b.eng": 2,
    "bachelor": 2,
}

def encode_education(edu_str):
    """Map free-text education field to numeric level."""
    if not isinstance(edu_str, str):
        return 1
    edu_lower = edu_str.strip().lower()
    for key, val in EDUCATION_MAP.items():
        if key in edu_lower:
            return val
    return 1


def encode_certification(cert_str):
    """1 if any certification present, 0 if None/empty."""
    if not isinstance(cert_str, str):
        return 0
    return 0 if cert_str.strip().lower() in ("none", "", "nan") else 1


def count_skills(skills_str):
    """Count number of comma-separated skills."""
    if not isinstance(skills_str, str):
        return 0
    return len([s.strip() for s in skills_str.split(",") if s.strip()])


def engineer_features(df):
    """Build feature matrix from raw CSV columns."""
    df = df.copy()

    # Numeric columns
    df["experience_years"] = pd.to_numeric(df["Experience (Years)"], errors="coerce").fillna(0)
    df["projects_count"]   = pd.to_numeric(df["Projects Count"],     errors="coerce").fillna(0)

    # Derived
    df["education_level"]  = df["Education"].apply(encode_education)
    df["has_certification"] = df["Certifications"].apply(encode_certification)
    df["skills_count"]      = df["Skills"].apply(count_skills)

    # Salary expectation as a proxy for target seniority
    df["salary_expectation"] = pd.to_numeric(df["Salary Expectation ($)"], errors="coerce").fillna(0)

    # One-hot encode Job Role (top-level only)
    job_role_dummies = pd.get_dummies(df["Job Role"], prefix="role")
    df = pd.concat([df, job_role_dummies], axis=1)

    feature_cols = (
        ["experience_years", "projects_count", "education_level",
         "has_certification", "skills_count", "salary_expectation"]
        + list(job_role_dummies.columns)
    )

    return df[feature_cols], df["AI Score (0-100)"]


def train():
    print("=" * 60)
    print("HireReady — ATS Model Training")
    print("=" * 60)

    # ── Load data ──
    if not os.path.exists(CSV_PATH):
        print(f"[ERROR] Dataset not found at: {CSV_PATH}")
        sys.exit(1)

    df = pd.read_csv(CSV_PATH)
    print(f"[INFO] Loaded {len(df)} rows from {os.path.basename(CSV_PATH)}")

    # ── Feature engineering ──
    X, y = engineer_features(df)
    print(f"[INFO] Features: {list(X.columns)}")
    print(f"[INFO] Target range: {y.min():.0f} – {y.max():.0f}")

    # ── Train / test split ──
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ── Train GradientBoostingRegressor ──
    model = GradientBoostingRegressor(
        n_estimators=300,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        min_samples_leaf=5,
        random_state=42
    )
    model.fit(X_train, y_train)

    # ── Evaluate ──
    y_pred  = model.predict(X_test)
    r2      = r2_score(y_test, y_pred)
    rmse    = np.sqrt(mean_squared_error(y_test, y_pred))

    # Cross-validation
    cv_scores = cross_val_score(model, X, y, cv=5, scoring="r2")

    print(f"\n[RESULTS]")
    print(f"  Test R²   : {r2:.4f}")
    print(f"  Test RMSE : {rmse:.2f} points")
    print(f"  5-Fold CV R² : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Feature importances
    feature_names = list(X.columns)
    importances   = model.feature_importances_
    fi_sorted = sorted(zip(feature_names, importances), key=lambda x: -x[1])
    print(f"\n[FEATURE IMPORTANCES]")
    for name, imp in fi_sorted[:8]:
        bar = "█" * int(imp * 40)
        print(f"  {name:<25} {imp:.4f}  {bar}")

    # ── Save model + metadata ──
    metadata = {
        "model": model,
        "feature_cols": feature_names,
        "r2": r2,
        "rmse": rmse,
    }
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(metadata, f)

    print(f"\n[SAVED] Model → {MODEL_PATH}")
    print("=" * 60)
    return model, feature_names


if __name__ == "__main__":
    train()
