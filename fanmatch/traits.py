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
    "Efficiency": "Scores without wasting shots",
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


def load_players() -> tuple[pd.DataFrame, str]:
    """Load real stats if they've been downloaded, otherwise the sample file."""
    real = DATA_DIR / "players.csv"
    if real.exists():
        return pd.read_csv(real), "nba_api download (data/players.csv)"
    return pd.read_csv(DATA_DIR / "players_sample.csv"), "built-in sample (approximate 2024-25 stats)"


def _pct(series: pd.Series) -> pd.Series:
    """Percentile rank on a 0-100 scale."""
    return (series.rank(pct=True) * 100).round(0)


def add_traits(df: pd.DataFrame) -> pd.DataFrame:
    """Filter to real rotation players and add one column per trait."""
    df = df[(df["GP"] >= MIN_GAMES) & (df["MIN"] >= MIN_MINUTES)].copy()
    df = df.reset_index(drop=True)

    true_shooting = df["PTS"] / (2 * (df["FGA"] + 0.44 * df["FTA"]))
    # Only count 3P% for players who actually shoot threes.
    three_pct = df["FG3_PCT"].where(df["FG3A"] >= 2, 0)
    ast_to = df["AST"] / df["TOV"].clip(lower=0.5)

    df["Scoring"] = _pct(df["PTS"])
    df["Three-point shooting"] = _pct(_pct(df["FG3A"]) + _pct(three_pct))
    df["Efficiency"] = _pct(true_shooting)
    df["Getting to the rim"] = _pct(df["FTA"])
    df["Playmaking"] = _pct(df["AST"])
    df["Ball security"] = _pct(ast_to)
    df["Rebounding"] = _pct(df["REB"])
    df["Hustle"] = _pct(df["OREB"])
    df["Rim protection"] = _pct(df["BLK"])
    df["Perimeter defense"] = _pct(df["STL"])
    return df


def load_with_traits() -> tuple[pd.DataFrame, str]:
    df, source = load_players()
    return add_traits(df), source
