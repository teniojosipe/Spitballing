"""Download real NBA player stats with nba_api and save them to data/players.csv.

Run from the repo root:
    python data/fetch_stats.py --all                   # every season since 1996-97
    python data/fetch_stats.py --seasons 2024-25 2025-26
    python data/fetch_stats.py                         # just the current season

NBA.com's per-season player stats start in 1996-97, so that's as far back as
--all goes. Each season is saved in data/seasons/ as it downloads, so if the
download stops halfway, just run the same command again and it picks up where
it left off.

The app uses data/players.csv when it exists, and falls back to the small
hand-made data/players_sample.csv otherwise.
"""
import argparse
import datetime as dt
import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats, playerindex

DATA = Path(__file__).parent
SEASON_DIR = DATA / "seasons"
OUT = DATA / "players.csv"
FIRST_SEASON = 1996  # 1996-97
PAUSE = 2  # seconds between requests, so NBA.com doesn't block us

# The columns the rest of the app expects (same as players_sample.csv).
COLUMNS = [
    "PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "AGE", "GP", "MIN",
    "PTS", "REB", "OREB", "AST", "STL", "BLK", "TOV", "FGA", "FG_PCT", "FG3A",
    "FG3_PCT", "FTA", "FT_PCT", "SEASON",
]


def season_name(start_year: int) -> str:
    """1996 -> '1996-97'"""
    return f"{start_year}-{str(start_year + 1)[-2:]}"


def current_season_start() -> int:
    today = dt.date.today()
    return today.year if today.month >= 10 else today.year - 1  # seasons start in October


def call_with_retries(make_request, tries=4):
    """NBA.com is slow and sometimes times out, so try a few times."""
    for attempt in range(1, tries + 1):
        try:
            return make_request()
        except Exception as e:  # noqa: BLE001 - any network error, just retry
            if attempt == tries:
                raise
            wait = PAUSE * 2 ** attempt
            print(f"  request failed ({e.__class__.__name__}), retrying in {wait}s...")
            time.sleep(wait)


def fetch_season(season: str) -> pd.DataFrame:
    df = call_with_retries(lambda: leaguedashplayerstats.LeagueDashPlayerStats(
        season=season, per_mode_detailed="PerGame", timeout=60
    ).get_data_frames()[0])
    df["SEASON"] = season
    return df


def fetch_positions() -> pd.DataFrame:
    """One call that lists every player in NBA history with their position (G/F/C)."""
    print("Downloading player positions...")
    idx = call_with_retries(lambda: playerindex.PlayerIndex(
        historical_nullable="1", timeout=60
    ).get_data_frames()[0])
    idx = idx[["PERSON_ID", "POSITION"]].rename(columns={"PERSON_ID": "PLAYER_ID"})
    idx["POSITION"] = idx["POSITION"].fillna("").str[0].replace("", None)
    return idx


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true",
                        help="Download every season from 1996-97 to now.")
    parser.add_argument("--seasons", nargs="+", help="Seasons like 2024-25 2025-26.")
    parser.add_argument("--refresh", action="store_true",
                        help="Re-download seasons that are already saved.")
    args = parser.parse_args()

    now = current_season_start()
    if args.all:
        seasons = [season_name(y) for y in range(FIRST_SEASON, now + 1)]
    elif args.seasons:
        seasons = args.seasons
    else:
        seasons = [season_name(now)]

    SEASON_DIR.mkdir(exist_ok=True)
    for i, season in enumerate(seasons, 1):
        path = SEASON_DIR / f"{season}.csv"
        # Always refresh the season that's still being played.
        if path.exists() and not args.refresh and season != season_name(now):
            print(f"[{i}/{len(seasons)}] {season} already downloaded, skipping")
            continue
        print(f"[{i}/{len(seasons)}] Downloading {season}...")
        fetch_season(season).to_csv(path, index=False)
        time.sleep(PAUSE)

    # Combine every saved season into one file.
    stats = pd.concat([pd.read_csv(p) for p in sorted(SEASON_DIR.glob("*.csv"))],
                      ignore_index=True)
    try:
        stats = stats.merge(fetch_positions(), on="PLAYER_ID", how="left")
    except Exception as e:  # noqa: BLE001
        print(f"Couldn't get positions ({e.__class__.__name__}); everyone will be listed as F.")
        stats["POSITION"] = None
    stats["POSITION"] = stats["POSITION"].fillna("F")

    stats[COLUMNS].to_csv(OUT, index=False)
    print(f"Saved {len(stats)} player-seasons "
          f"({stats['SEASON'].nunique()} seasons, {stats['PLAYER_ID'].nunique()} players) to {OUT}")


if __name__ == "__main__":
    main()
