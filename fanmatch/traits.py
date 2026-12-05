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


CAREER = "Career averages (every season)"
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
    """Newest season first, then the career option."""
    return sorted(df["SEASON"].unique(), reverse=True) + [CAREER]


def career_averages(df: pd.DataFrame) -> pd.DataFrame:
    """One row per player: per-game stats averaged over their whole career,
    weighted by games played. Team and position come from their latest season."""
    key = "PLAYER_ID" if "PLAYER_ID" in df else "PLAYER_NAME"
    df = df.sort_values("SEASON").copy()
    df["_made3"] = df["FG3_PCT"] * df["FG3A"] * df["GP"]
    for col in PER_GAME:
        df[col] = df[col] * df["GP"]  # per-game -> season totals

    g = df.groupby(key)
    out = g[PER_GAME + ["GP", "_made3"]].sum()
    for col in PER_GAME:
        out[col] = out[col] / out["GP"]  # totals -> career per-game
    out["FG3_PCT"] = (out["_made3"] / (out["FG3A"] * out["GP"])).fillna(0)
    last = g[["PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "AGE"]].last()
    years = g["SEASON"].agg(lambda s: f"{s.iloc[0][:4]}-{int(s.iloc[-1][:4]) + 1}")
    out = out.drop(columns="_made3").join(last).assign(SEASON=years)
    return out.reset_index(drop=key == "PLAYER_NAME")


def pick_pool(df: pd.DataFrame, choice: str) -> pd.DataFrame:
    """The players to match against: one season, or everyone's career averages."""
    if choice == CAREER:
        # With only a season or two downloaded, nobody has 150 games yet.
        enough_history = df["SEASON"].nunique() > 2
        return add_traits(career_averages(df),
                          min_games=CAREER_MIN_GAMES if enough_history else MIN_GAMES)
    return add_traits(df[df["SEASON"] == choice])


def _pct(series: pd.Series) -> pd.Series:
    """Percentile rank on a 0-100 scale."""
    return (series.rank(pct=True) * 100).round(0)


def add_traits(df: pd.DataFrame, min_games: int = MIN_GAMES) -> pd.DataFrame:
    """Filter to real rotation players and add one column per trait."""
    df = df[(df["GP"] >= min_games) & (df["MIN"] >= MIN_MINUTES)].copy()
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

