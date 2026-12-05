"""Download real NBA player stats with nba_api and save them to data/players.csv.

Run from the repo root:
    python data/fetch_stats.py                      # latest full season
    python data/fetch_stats.py --seasons 2024-25 2025-26

The app uses data/players.csv when it exists, and falls back to the small
hand-made data/players_sample.csv otherwise.
"""
import argparse
import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats, playerindex

OUT = Path(__file__).parent / "players.csv"

# The columns the rest of the app expects (same as players_sample.csv).
COLUMNS = [
    "PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "AGE", "GP", "MIN", "PTS",
    "REB", "OREB", "AST", "STL", "BLK", "TOV", "FGA", "FG_PCT", "FG3A",
    "FG3_PCT", "FTA", "FT_PCT",
]


def fetch_season(season: str) -> pd.DataFrame:
    print(f"Downloading {season} per-game stats...")
    stats = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season, per_mode_detailed="PerGame", timeout=60
    ).get_data_frames()[0]
    time.sleep(1)  # be polite to stats.nba.com

    # Positions (G / F / C) come from a different endpoint.
    print(f"Downloading {season} player positions...")
    index = playerindex.PlayerIndex(season=season, timeout=60).get_data_frames()[0]
    index = index[["PERSON_ID", "POSITION"]].rename(columns={"PERSON_ID": "PLAYER_ID"})
    index["POSITION"] = index["POSITION"].fillna("F").str[0].replace("", "F")
    time.sleep(1)

    df = stats.merge(index, on="PLAYER_ID", how="left")
    df["POSITION"] = df["POSITION"].fillna("F")
    df = df[COLUMNS].copy()
    df["SEASON"] = season
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seasons", nargs="+", default=["2025-26"],
                        help="Seasons like 2025-26. When you give several, each "
                             "player's most recent season is kept.")
    args = parser.parse_args()

    frames = [fetch_season(s) for s in args.seasons]
    df = pd.concat(frames, ignore_index=True)
    # Keep each player's most recent season only.
    df = df.sort_values("SEASON").drop_duplicates("PLAYER_NAME", keep="last")
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} players to {OUT}")


if __name__ == "__main__":
    main()
