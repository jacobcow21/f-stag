"""
Expected Goals (xG) model.

Plan:
  v1 — Logistic regression baseline: distance, angle, body part, situation
  v2 — XGBoost with spatial features: freeze frame (defenders in lane),
        shot technique, preceding action type/distance, game state

Input:  Shot event DataFrame (one row per shot)
Output: xG probability per shot [0.0, 1.0]
"""

import pickle
from pathlib import Path
from typing import Union

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ARTIFACTS_DIR = Path(__file__).parents[2] / "ml" / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "xg_v1.pkl"

NUMERIC_FEATURES = ["distance_to_goal", "angle_to_goal", "is_in_box", "under_pressure"]
CATEGORICAL_FEATURES = ["body_part", "shot_type"]


def _build_feature_matrix(shot_df: pd.DataFrame) -> pd.DataFrame:
    df = shot_df.copy()

    df["is_in_box"] = df["is_in_box"].astype(float)
    df["under_pressure"] = df["under_pressure"].astype(float)

    dummies = pd.get_dummies(df[CATEGORICAL_FEATURES], prefix=CATEGORICAL_FEATURES, drop_first=False)

    X = pd.concat([df[NUMERIC_FEATURES], dummies], axis=1)
    return X.fillna(0.0)


def train(parquet_path: Union[str, Path]) -> tuple:
    """
    Fit LogisticRegression on shot data.

    Returns (train_auc, train_log_loss). Saves fitted pipeline to
    backend/ml/artifacts/xg_v1.pkl alongside the column list needed at
    predict time.
    """
    df = pd.read_parquet(parquet_path)
    df = df.dropna(subset=["is_goal"])

    X = _build_feature_matrix(df)
    y = df["is_goal"].astype(int)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("lr", LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs")),
    ])
    pipe.fit(X, y)

    y_prob = pipe.predict_proba(X)[:, 1]
    auc = roc_auc_score(y, y_prob)
    ll = log_loss(y, y_prob)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    artifact = {"pipeline": pipe, "feature_columns": list(X.columns)}
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(artifact, f)

    return auc, ll


def predict(model: dict, shot_df: pd.DataFrame) -> pd.Series:
    """
    Return xG float per row.

    `model` is the dict loaded from xg_v1.pkl (keys: pipeline, feature_columns).
    """
    pipe = model["pipeline"]
    expected_cols = model["feature_columns"]

    X = _build_feature_matrix(shot_df)
    X = X.reindex(columns=expected_cols, fill_value=0.0)

    probs = pipe.predict_proba(X)[:, 1]
    return pd.Series(probs, index=shot_df.index, name="xg")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Train xG v1 model")
    parser.add_argument(
        "--parquet",
        default=str(Path(__file__).parents[3] / "data" / "processed" / "shots_comp11_season27.parquet"),
    )
    args = parser.parse_args()

    print(f"Training on {args.parquet} ...")
    auc, ll = train(args.parquet)
    print(f"Train AUC:      {auc:.4f}")
    print(f"Train log-loss: {ll:.4f}")
    print(f"Model saved → {MODEL_PATH}")
