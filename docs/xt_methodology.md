# xT Model Methodology

**Status: implemented** — `backend/ml/models/xt_model.py`

## Approach

Grid-based Expected Threat following Karun Singh (2019). StatsBomb 120×80 yard
pitch divided into 12 columns × 8 rows = 96 zones. For each zone (i, j):

- **shot_probability** = shots from zone / (shots + moves from zone)
- **score_probability** = goals from zone / shots from zone
- **move_probability** = 1 − shot_probability

xT is solved via value iteration (10 passes converges well in practice):

```
xT[i,j] = shot_prob[i,j] × score_prob[i,j]
         + move_prob[i,j] × Σ_{k,l} T[i,j,k,l] × xT[k,l]
```

where `T[i,j,k,l]` is the empirical probability of moving the ball from zone
(i,j) to zone (k,l), estimated from all Pass and Carry events.

## Training data

La Liga 2015/16 (StatsBomb open data, competition_id=11, season_id=27).
Events used: `Pass` (with `pass_end_location`), `Carry` (with
`carry_end_location`), `Shot` (with `shot_outcome`).

## Artifacts

| File | Shape | Description |
|------|-------|-------------|
| `backend/ml/artifacts/xt_grid.npy` | (8, 12) float64 | xT value per zone |
| `backend/ml/artifacts/xt_transition_matrix.npy` | (8, 12, 8, 12) float64 | Normalized move transition probabilities |

## Output interpretation

`score_move(grid, from_loc, to_loc)` returns the xT delta for a pass or carry.
Positive values indicate the ball moved into a more threatening zone.
Typical range: −0.05 (backward pass) to +0.15 (key pass into the box).

## Running

```bash
cd backend
python -m ml.models.xt_model
```

Saves both artifacts to `backend/ml/artifacts/`.

See `docs/plans/active/features.md` for feature status.
