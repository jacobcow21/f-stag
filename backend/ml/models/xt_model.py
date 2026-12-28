"""
Expected Threat (xT) / Possession Value model.

Grid-based approach: divide pitch into 12×8 zones, compute probability of
scoring within K actions from each zone via value iteration.
Reference: Karun Singh (2019) xT methodology.

Input:  StatsBomb events DataFrame (Pass, Carry, Shot events)
Output: xT delta per action (value gained by moving ball from zone A → B)
"""

import logging
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

PITCH_LENGTH = 120.0
PITCH_WIDTH = 80.0
GRID_COLS = 12
GRID_ROWS = 8
CELL_W = PITCH_LENGTH / GRID_COLS   # 10.0 yards per column
CELL_H = PITCH_WIDTH / GRID_ROWS    # 10.0 yards per row
N_ZONES = GRID_ROWS * GRID_COLS     # 96

ARTIFACTS_DIR = Path(__file__).parents[2] / "artifacts"

DEFAULT_COMPETITION_ID = 11
DEFAULT_SEASON_ID = 27


def _loc_to_zone(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    cols = np.clip((x / CELL_W).astype(int), 0, GRID_COLS - 1)
    rows = np.clip((y / CELL_H).astype(int), 0, GRID_ROWS - 1)
    return rows, cols


def _extract_xy(loc_series: pd.Series) -> tuple[pd.Series, pd.Series]:
    xs = loc_series.apply(
        lambda l: float(l[0]) if isinstance(l, list) and len(l) >= 2 else np.nan
    )
    ys = loc_series.apply(
        lambda l: float(l[1]) if isinstance(l, list) and len(l) >= 2 else np.nan
    )
    return xs, ys


def _event_type_str(val) -> str:
    """Normalize StatsBomb event type to string (may be a dict with 'name' key)."""
    if isinstance(val, dict):
        return val.get("name", "")
    return str(val)


def build_grid(events_df: pd.DataFrame) -> np.ndarray:
    """
    Compute 12×8 xT grid from StatsBomb events DataFrame via value iteration.

    For each zone (row, col):
      - shot_probability  = shots from zone / (shots + moves from zone)
      - score_probability = goals from zone / shots from zone
      - xT solved iteratively:
          xT[i,j] = shot_prob[i,j] * score_prob[i,j]
                   + move_prob[i,j] * Σ T[i,j,k,l] * xT[k,l]

    Also saves the zone transition matrix to
    backend/ml/artifacts/xt_transition_matrix.npy as a side-effect.

    Args:
        events_df: concatenated StatsBomb events (any competition/season)

    Returns:
        ndarray of shape (8, 12) — grid[row, col] = xT value for that zone
    """
    shots_count = np.zeros((GRID_ROWS, GRID_COLS))
    goals_count = np.zeros((GRID_ROWS, GRID_COLS))
    moves_count = np.zeros((GRID_ROWS, GRID_COLS))
    # T_flat[from_zone, to_zone] counts
    T_flat = np.zeros((N_ZONES, N_ZONES))

    # Normalize type column once
    type_col = events_df["type"].apply(_event_type_str)

    # --- Shots ---
    s = events_df[type_col == "Shot"].copy()
    if not s.empty:
        sx, sy = _extract_xy(s["location"])
        mask = sx.notna() & sy.notna()
        s, sx, sy = s[mask], sx[mask], sy[mask]
        if not s.empty:
            rows, cols = _loc_to_zone(sx.values, sy.values)
            np.add.at(shots_count, (rows, cols), 1)

            def _is_goal(outcome) -> bool:
                if isinstance(outcome, dict):
                    return outcome.get("name") == "Goal"
                return outcome == "Goal"

            is_goal = s["shot_outcome"].apply(_is_goal).values
            np.add.at(goals_count, (rows[is_goal], cols[is_goal]), 1)

    def _process_moves(df: pd.DataFrame, end_col: str) -> None:
        if df.empty or end_col not in df.columns:
            return
        x0, y0 = _extract_xy(df["location"])
        x1, y1 = _extract_xy(df[end_col])
        mask = x0.notna() & y0.notna() & x1.notna() & y1.notna()
        x0, y0, x1, y1 = x0[mask], y0[mask], x1[mask], y1[mask]
        if x0.empty:
            return
        rf, cf = _loc_to_zone(x0.values, y0.values)
        rt, ct = _loc_to_zone(x1.values, y1.values)
        np.add.at(moves_count, (rf, cf), 1)
        from_flat = rf * GRID_COLS + cf
        to_flat = rt * GRID_COLS + ct
        np.add.at(T_flat, (from_flat, to_flat), 1)

    _process_moves(events_df[type_col == "Pass"].copy(), "pass_end_location")
    _process_moves(events_df[type_col == "Carry"].copy(), "carry_end_location")

    # --- Probabilities ---
    total = shots_count + moves_count
    shot_prob = np.where(total > 0, shots_count / total, 0.0)
    move_prob = np.where(total > 0, moves_count / total, 0.0)
    score_prob = np.where(shots_count > 0, goals_count / shots_count, 0.0)

    # Normalize transition matrix; reshape to (8, 12, 8, 12) for einsum
    row_sums = T_flat.sum(axis=1, keepdims=True)
    T_norm = np.where(row_sums > 0, T_flat / row_sums, 0.0)
    T = T_norm.reshape(GRID_ROWS, GRID_COLS, GRID_ROWS, GRID_COLS)

    # --- Value iteration (10 passes converges well in practice) ---
    xT = shot_prob * score_prob
    for _ in range(10):
        xT = shot_prob * score_prob + move_prob * np.einsum("ijkl,kl->ij", T, xT)

    # Save transition matrix artifact
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    np.save(ARTIFACTS_DIR / "xt_transition_matrix.npy", T)
    log.info("Saved transition matrix → %s/xt_transition_matrix.npy", ARTIFACTS_DIR)

    return xT


def score_move(
    grid: np.ndarray,
    from_location: list,
    to_location: list,
) -> float:
    """
    xT delta for a ball carry or pass.

    Args:
        grid: (8, 12) xT array from build_grid()
        from_location: [x, y] start coordinates (StatsBomb pitch: 120×80)
        to_location:   [x, y] end coordinates

    Returns:
        xT gain — positive = increased scoring threat
    """
    r_from, c_from = _loc_to_zone(
        np.array([float(from_location[0])]),
        np.array([float(from_location[1])]),
    )
    r_to, c_to = _loc_to_zone(
        np.array([float(to_location[0])]),
        np.array([float(to_location[1])]),
    )
    return float(grid[r_to[0], c_to[0]] - grid[r_from[0], c_from[0]])


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=FutureWarning)
    warnings.filterwarnings("ignore", message="credentials were not supplied")
    from statsbombpy import sb

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    log.info(
        "Training xT model — La Liga 15/16 (competition=%d season=%d)",
        DEFAULT_COMPETITION_ID,
        DEFAULT_SEASON_ID,
    )

    matches = sb.matches(
        competition_id=DEFAULT_COMPETITION_ID,
        season_id=DEFAULT_SEASON_ID,
    )
    log.info("Found %d matches", len(matches))

    all_events: list[pd.DataFrame] = []
    for _, match in matches.iterrows():
        mid = int(match["match_id"])
        home = match.get("home_team", "?")
        away = match.get("away_team", "?")
        try:
            ev = sb.events(match_id=mid)
            all_events.append(ev)
            log.info("  Loaded match %d (%s vs %s)", mid, home, away)
        except Exception as exc:
            log.warning("  Skipping match %d: %s", mid, exc)

    if not all_events:
        log.error("No events loaded.")
        raise SystemExit(1)

    events_df = pd.concat(all_events, ignore_index=True)
    log.info("Total events: %d", len(events_df))

    xT_grid = build_grid(events_df)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    grid_path = ARTIFACTS_DIR / "xt_grid.npy"
    np.save(grid_path, xT_grid)
    log.info("xT grid saved → %s", grid_path)
    log.info(
        "Grid shape: %s | max xT: %.4f | mean xT: %.4f",
        xT_grid.shape,
        float(xT_grid.max()),
        float(xT_grid.mean()),
    )
