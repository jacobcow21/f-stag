# xG Model Methodology

## v1 — Logistic Regression Baseline

**Status: trained** (`backend/ml/artifacts/xg_v1.pkl`)

### Features

| Feature | Type | Description |
|---------|------|-------------|
| `distance_to_goal` | numeric | Euclidean distance to goal center (120, 40) in yards |
| `angle_to_goal` | numeric | Subtended angle (radians) between goalposts from shot location |
| `is_in_box` | binary | 1 if x > 102 and 18 < y < 62 (StatsBomb coords) |
| `under_pressure` | binary | StatsBomb pressure flag |
| `body_part_*` | one-hot | Head, Left Foot, Right Foot, No Touch (drop_first=False) |
| `shot_type_*` | one-hot | Open Play, Free Kick, Corner, Penalty (drop_first=False) |

Technique is excluded in v1 (high cardinality, sparse).

### Training

- Dataset: La Liga 2015/16 (competition 11, season 27), StatsBomb open data
- Algorithm: `sklearn.linear_model.LogisticRegression` (lbfgs solver, C=1.0, max_iter=1000)
- Features scaled with `StandardScaler` inside a `Pipeline`
- Artifact saved to `backend/ml/artifacts/xg_v1.pkl` as `{pipeline, feature_columns}`

### Evaluation (train set)

| Metric | Value |
|--------|-------|
| AUC-ROC | 0.8053 |
| Log-loss | 0.2807 |

Benchmark: StatsBomb's own xG model (included in data as `statsbomb_xg`) is the target to beat in v2.

### Known Limitations

- Train-only evaluation — no held-out test set yet
- No freeze-frame features (defenders in lane, goalkeeper position)
- No preceding-action context (counter-attack vs build-up)
- Calibration not assessed

## v2 — XGBoost with Spatial Features (planned)

See `docs/plans/active/features.md` for status.
