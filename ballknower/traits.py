"""Turn raw box-score stats into easy-to-read playstyle traits (0-100).

Every trait is a percentile: 90 means "better at this than 90% of players
in the dataset". That keeps every trait on the same scale, so we can compare
players and match them to what a fan likes.
"""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Trait name -> short description shown in the app.
TRAITS = {
    "Scoring": "Puts up a lot of points",
    "Three-point shooting": "Shoots lots of threes and makes them",
    "Efficiency": "Scores efficiently on real volume (points added over an average shooter)",
    "Getting to the rim": "Attacks the basket and draws fouls",
    "Playmaking": "Creates shots for teammates",
    "Ball security": "Rarely turns it over for how much they handle it",
    "Rebounding": "Owns the boards",
    "Hustle": "Crashes the offensive glass and grabs extra possessions",
    "Rim protection": "Blocks and scares away shots at the rim",
    "Perimeter defense": "Pokes balls loose and gets steals",
}

MIN_GAMES = 20
MIN_MINUTES = 15.0


# The three ways to look at players. The 3-year average smooths out one
# lucky or injury-shortened season, so it's the default.
THREE_YEAR = "3-year average"
ONE_SEASON = "Single season"
CAREER = "Career averages"
VIEWS = [THREE_YEAR, ONE_SEASON, CAREER]

THREE_YEAR_MIN_GAMES = 82  # a full season's worth of games across the 3 years
CAREER_MIN_GAMES = 150

# Per-game stats that get averaged across seasons for career numbers.
PER_GAME = ["MIN", "PTS", "REB", "OREB", "AST", "STL", "BLK", "TOV", "FGA", "FG3A", "FTA"]


def load_players() -> tuple[pd.DataFrame, str]:
    """Load real stats if they've been downloaded, otherwise the sample file.

    Each row is one player in one season (the SEASON column).
    """
    real = DATA_DIR / "players.csv"
    if real.exists():
        return pd.read_csv(real), "NBA.com download (data/players.csv)"
    return pd.read_csv(DATA_DIR / "players_sample.csv"), "built-in sample (approximate 2024-25 stats)"


def season_choices(df: pd.DataFrame) -> list[str]:
    """Every season in the data, newest first."""
    return sorted(df["SEASON"].unique(), reverse=True)


def multi_season_averages(df: pd.DataFrame) -> pd.DataFrame:
    """One row per player: per-game stats averaged over all the seasons in df.

    Seasons are weighted by games played, so a 20-game injury season counts
    much less than an 80-game one. Team and position come from the latest season.
    """
    key = "PLAYER_ID" if "PLAYER_ID" in df else "PLAYER_NAME"
    df = df.sort_values("SEASON").copy()
    df["_made3"] = df["FG3_PCT"] * df["FG3A"] * df["GP"]
    df["_made"] = df["FG_PCT"] * df["FGA"] * df["GP"]
    for col in PER_GAME:
        df[col] = df[col] * df["GP"]  # per-game -> season totals

    g = df.groupby(key)
    out = g[PER_GAME + ["GP", "_made3", "_made"]].sum()
    for col in PER_GAME:
        out[col] = out[col] / out["GP"]  # totals -> career per-game
    out["FG3_PCT"] = (out["_made3"] / (out["FG3A"] * out["GP"])).fillna(0)
    out["FG_PCT"] = (out["_made"] / (out["FGA"] * out["GP"])).fillna(0)
    last = g[["PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "AGE"]].last()
    years = g["SEASON"].agg(lambda s: f"{s.iloc[0][:4]}-{int(s.iloc[-1][:4]) + 1}")
    out = out.drop(columns=["_made3", "_made"]).join(last).assign(SEASON=years)
    return out.reset_index(drop=key == "PLAYER_NAME")


def last_n_seasons(df: pd.DataFrame, end_season: str, n: int = 3) -> list[str]:
    """The n seasons up to and including end_season (fewer if not downloaded)."""
    return [s for s in season_choices(df) if s <= end_season][:n]


def pick_pool(df: pd.DataFrame, view: str, season: str | None = None) -> pd.DataFrame:
    """The players to match against.

    view: THREE_YEAR (3 seasons ending at `season`), ONE_SEASON or CAREER.
    """
    if view == ONE_SEASON:
        return add_traits(df[df["SEASON"] == season])

    if view == THREE_YEAR:
        window = last_n_seasons(df, season)
        # Only players who played in the chosen season, so retired players drop off.
        active = df.loc[df["SEASON"] == season, "PLAYER_NAME"]
        df = df[df["SEASON"].isin(window) & df["PLAYER_NAME"].isin(active)]
        min_games = THREE_YEAR_MIN_GAMES if len(window) == 3 else MIN_GAMES
    else:
        # With only a season or two downloaded, nobody has 150 games yet.
        min_games = CAREER_MIN_GAMES if df["SEASON"].nunique() > 2 else MIN_GAMES
    return add_traits(multi_season_averages(df), min_games=min_games)


def efficiency_on_volume(df: pd.DataFrame) -> pd.Series:
    """Volume-adjusted efficiency: extra points per game a player scores
    compared with an average shooter taking the same number of shots.

    (player TS% - average TS%) x scoring attempts per game.
    A star who shoots 62% on 22 shots a game adds a lot; a backup big who
    shoots 70% on 5 dunks a game adds a little. That's then blended with shot
    volume, so efficiency only ranks high if it comes with real volume.
    Returns a 0-1 score (higher = better).
    """
    attempts = df["FGA"] + 0.44 * df["FTA"]
    ts = df["PTS"] / (2 * attempts.clip(lower=0.1))
    league_ts = df["PTS"].sum() / (2 * attempts.sum())  # average of this pool
    added = (ts - league_ts) * 2 * attempts
    # Blend in shot volume so low-usage finishers don't top the list.
    # Raise VOLUME_WEIGHT to favor stars even more, lower it to favor pure efficiency.
    VOLUME_WEIGHT = 0.4
    score = (1 - VOLUME_WEIGHT) * added.rank(pct=True) + VOLUME_WEIGHT * attempts.rank(pct=True)
    return score


def _pct(series: pd.Series) -> pd.Series:
    """Percentile rank on a 0-100 scale."""
    return (series.rank(pct=True) * 100).round(0)


def add_traits(df: pd.DataFrame, min_games: int = MIN_GAMES) -> pd.DataFrame:
    """Filter to real rotation players and add one column per trait."""
    df = df[(df["GP"] >= min_games) & (df["MIN"] >= MIN_MINUTES)].copy()
    df = df.reset_index(drop=True)

    # Only count 3P% for players who actually shoot threes.
    three_pct = df["FG3_PCT"].where(df["FG3A"] >= 2, 0)
    ast_to = df["AST"] / df["TOV"].clip(lower=0.5)

    df["Scoring"] = _pct(df["PTS"])
    df["Three-point shooting"] = _pct(_pct(df["FG3A"]) + _pct(three_pct))
    df["Efficiency"] = _pct(efficiency_on_volume(df))
    df["Getting to the rim"] = _pct(df["FTA"])
    df["Playmaking"] = _pct(df["AST"])
    df["Ball security"] = _pct(ast_to)
    df["Rebounding"] = _pct(df["REB"])
    df["Hustle"] = _pct(df["OREB"])
    df["Rim protection"] = _pct(df["BLK"])
    df["Perimeter defense"] = _pct(df["STL"])
    return df

