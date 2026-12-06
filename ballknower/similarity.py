"""'Players like X': compare a player with every player-season in history.

How it works, in plain terms:

1. Every player-season becomes a profile of the stats in SIM_FEATURES, each
   turned into a percentile *within that season* (per 36 minutes). Comparing
   within a season means a 2001 big man who took one three a game is compared
   fairly with today's bigs, since the league shot far fewer threes back then.
2. The player you pick gets the average of their profiles over the seasons
   you're looking at (one season, the last 3, or their whole career).
3. Similarity = 100 minus twice the average gap between the two profiles
   (weighted RMS, in percentile points). So:
      - an average gap of  5 points -> 90 (near twins, rare)
      - an average gap of 10 points -> 80 (clearly similar)
      - an average gap of 20 points -> 60 (some overlap)
   Each other player shows up once, with the season that matched best.
"""
import numpy as np
import pandas as pd

from .matching import highlight_url
from .traits import MIN_GAMES, MIN_MINUTES, efficiency_on_volume

# Feature -> (label, weight). Bigger weight = matters more for similarity.
SIM_FEATURES = {
    "pts": ("Scoring", 1.0),
    "fga": ("Shot volume", 0.5),
    "ts": ("Efficiency", 0.75),
    "fg3a": ("Three-point volume", 1.25),
    "fg3_pct": ("Three-point %", 0.5),
    "fta": ("Free-throw trips", 0.75),
    "ast": ("Passing", 1.0),
    "tov": ("Turnovers", 0.5),
    "oreb": ("Offensive boards", 0.75),
    "dreb": ("Defensive boards", 0.75),
    "stl": ("Steals", 0.75),
    "blk": ("Shot blocking", 1.5),
    "size": ("Position / size", 1.5),
}
FEATURE_COLS = list(SIM_FEATURES)
WEIGHTS = np.array([w for _, w in SIM_FEATURES.values()])
SIZE = {"G": 0.0, "F": 50.0, "C": 100.0}


def _pct(s):
    return s.rank(pct=True) * 100


def season_profiles(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per player-season, with every feature as a 0-100 percentile."""
    df = raw[(raw["GP"] >= MIN_GAMES) & (raw["MIN"] >= MIN_MINUTES)].copy()
    per36 = 36 / df["MIN"]
    df["_pts"], df["_fga"] = df["PTS"] * per36, df["FGA"] * per36
    df["_fg3a"], df["_fta"] = df["FG3A"] * per36, df["FTA"] * per36
    df["_ast"], df["_tov"] = df["AST"] * per36, df["TOV"] * per36
    df["_oreb"] = df["OREB"] * per36
    df["_dreb"] = (df["REB"] - df["OREB"]) * per36
    df["_stl"], df["_blk"] = df["STL"] * per36, df["BLK"] * per36
    # Volume-adjusted efficiency, compared with that season's league average.
    df["_ts"] = 0.0
    for _, season_rows in df.groupby("SEASON"):
        df.loc[season_rows.index, "_ts"] = efficiency_on_volume(season_rows)
    df["_fg3_pct"] = df["FG3_PCT"].where(df["FG3A"] >= 1.5, 0)

    by_season = df.groupby("SEASON")
    for f in FEATURE_COLS:
        if f != "size":
            df[f] = by_season[f"_{f}"].rank(pct=True) * 100
    df["size"] = df["POSITION"].map(SIZE).fillna(50.0)
    keep = ["PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "SEASON"] + FEATURE_COLS
    return df[keep].reset_index(drop=True)


def target_profile(profiles: pd.DataFrame, name: str, seasons=None) -> pd.Series:
    """The player's average profile over `seasons` (None = whole career)."""
    rows = profiles[profiles["PLAYER_NAME"] == name]
    if seasons is not None and rows["SEASON"].isin(seasons).any():
        rows = rows[rows["SEASON"].isin(seasons)]
    return rows[FEATURE_COLS].mean()


def similarity(profile: pd.Series, others: pd.DataFrame) -> np.ndarray:
    gaps = others[FEATURE_COLS].to_numpy() - profile[FEATURE_COLS].to_numpy(dtype=float)
    rms = np.sqrt((gaps ** 2 * WEIGHTS).sum(axis=1) / WEIGHTS.sum())
    return np.clip(100 - 2 * rms, 0, 100)


def players_like(profiles, name, seasons=None, only_seasons=None, top_n=10):
    """Most similar other players, each shown with their best-matching season.

    only_seasons: limit the candidates to these seasons (e.g. 'today's players').
    """
    target = target_profile(profiles, name, seasons)
    pool = profiles[profiles["PLAYER_NAME"] != name]
    if only_seasons is not None:
        pool = pool[pool["SEASON"].isin(only_seasons)]
    if pool.empty or target.isna().all():
        return pool.assign(Similarity=[], Difference=[], Highlights=[]).head(0)

    out = pool.assign(Similarity=similarity(target, pool).round(0))
    out = (out.sort_values("Similarity", ascending=False)
              .drop_duplicates("PLAYER_NAME").head(top_n).copy())
    out["Difference"] = out.apply(lambda r: biggest_gap(target, r), axis=1)
    out["Highlights"] = (out["PLAYER_NAME"] + " " + out["SEASON"]).map(highlight_url)
    return out


def biggest_gap(target: pd.Series, row: pd.Series) -> str:
    """The stat where two players differ most, e.g. 'Shot blocking (less)'."""
    gaps = {f: row[f] - target[f] for f in FEATURE_COLS}
    f = max(gaps, key=lambda k: abs(gaps[k]) * SIM_FEATURES[k][1])
    if abs(gaps[f]) < 10:
        return "Very close everywhere"
    if f == "size":
        return "Plays a different position"
    return f"{SIM_FEATURES[f][0]} ({'more' if gaps[f] > 0 else 'less'})"
