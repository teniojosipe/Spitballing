"""Matching logic: quiz answers -> trait weights -> ranked players."""
from urllib.parse import quote_plus

import numpy as np
import pandas as pd

from .traits import TRAITS

TRAIT_NAMES = list(TRAITS)

# Each quiz answer nudges some traits up. Numbers are how much it matters.
EXCITES_YOU = {
    "Deep threes and big shots": {"Three-point shooting": 3, "Scoring": 1},
    "Dunks and attacking the rim": {"Getting to the rim": 3, "Scoring": 1, "Hustle": 1},
    "Flashy passes and running the show": {"Playmaking": 3, "Ball security": 1},
    "Blocks and lockdown defense": {"Rim protection": 2, "Perimeter defense": 2},
    "Big men who dominate inside": {"Rebounding": 2, "Rim protection": 1, "Efficiency": 1, "Hustle": 1},
}

YOUR_GAME = {
    "Shooter - I live behind the arc": {"Three-point shooting": 2},
    "Slasher - I drive to the hoop": {"Getting to the rim": 2},
    "Point guard - I set people up": {"Playmaking": 2, "Ball security": 1},
    "Defender - I take pride in stops": {"Perimeter defense": 2, "Rim protection": 1},
    "Big - I rebound and protect the paint": {"Rebounding": 2, "Rim protection": 1},
    "I don't really play": {},
}

# Height mostly decides which positions feel relatable.
YOUR_SIZE = {
    "Under 6'0\"": {"G": 1.0, "F": 0.4, "C": 0.1},
    "6'0\" - 6'5\"": {"G": 1.0, "F": 0.8, "C": 0.3},
    "6'6\" - 6'9\"": {"G": 0.5, "F": 1.0, "C": 0.7},
    "6'10\" or taller": {"G": 0.2, "F": 0.7, "C": 1.0},
    "Doesn't matter to me": {"G": 1.0, "F": 1.0, "C": 1.0},
}

OFFENSE_TRAITS = {"Scoring", "Three-point shooting", "Efficiency", "Getting to the rim",
                  "Playmaking", "Ball security"}
DEFENSE_TRAITS = {"Rim protection", "Perimeter defense", "Rebounding", "Hustle"}


def highlight_url(player_name: str) -> str:
    return "https://www.youtube.com/results?search_query=" + quote_plus(f"{player_name} highlights")


def build_weights(excites, your_game, offense_vs_defense):
    """Combine quiz answers into one weight per trait.

    offense_vs_defense: 0 = all defense, 100 = all offense.
    """
    weights = {t: 0.5 for t in TRAIT_NAMES}  # small baseline so nothing is ignored
    for choice in excites:
        for trait, w in EXCITES_YOU[choice].items():
            weights[trait] += w
    for trait, w in YOUR_GAME[your_game].items():
        weights[trait] += w
    off = offense_vs_defense / 100
    for t in weights:
        weights[t] *= (0.5 + off) if t in OFFENSE_TRAITS else (1.5 - off)
    return weights


def match_players(df, weights, size="Doesn't matter to me", hometown=None,
                  star_power=50, top_n=10):
    """Score every player and return the best matches.

    star_power: 0 = show me hidden gems, 100 = show me the superstars.
    """
    w = np.array([weights[t] for t in TRAIT_NAMES])
    traits = df[TRAIT_NAMES].to_numpy() / 100
    style_fit = traits @ w / w.sum()  # weighted average of the traits you care about

    stardom = (df["PTS"].rank(pct=True) + df["MIN"].rank(pct=True)).to_numpy() / 2
    s = star_power / 100
    star_fit = s * stardom + (1 - s) * (1 - stardom)

    size_fit = df["POSITION"].map(YOUR_SIZE[size]).fillna(0.5).to_numpy()

    score = 0.65 * style_fit + 0.2 * star_fit + 0.15 * size_fit
    if hometown:
        score = score + np.where(df["TEAM_ABBREVIATION"] == hometown, 0.08, 0)

    out = df.assign(Match=(score * 100).round(0))
    out = out.sort_values("Match", ascending=False).head(top_n).copy()
    out["Why"] = out.apply(lambda row: why(row, weights), axis=1)
    out["Highlights"] = out["PLAYER_NAME"].map(highlight_url)
    return out


def why(row, weights, n=3):
    """The traits that most explain this match, e.g. 'Playmaking 95, Scoring 88'."""
    contrib = {t: row[t] * weights[t] for t in TRAIT_NAMES}
    best = sorted(contrib, key=contrib.get, reverse=True)[:n]
    return ", ".join(f"{t} {int(row[t])}" for t in best)


def similar_players(df, player_name, top_n=10):
    """Players whose trait profile looks most like the chosen player's.

    Uses cosine similarity on z-scored traits, so it compares *shape* of the
    game (shooter vs. big vs. playmaker), not just how good someone is.
    """
    X = df[TRAIT_NAMES].to_numpy(dtype=float)
    X = (X - X.mean(axis=0)) / X.std(axis=0)
    idx = df.index[df["PLAYER_NAME"] == player_name][0]
    target = X[idx]
    sims = X @ target / (np.linalg.norm(X, axis=1) * np.linalg.norm(target) + 1e-9)
    out = df.assign(Similarity=(sims * 100).round(0))
    out = out[out["PLAYER_NAME"] != player_name]
    out = out.sort_values("Similarity", ascending=False).head(top_n).copy()
    out["Highlights"] = out["PLAYER_NAME"].map(highlight_url)
    return out


def starter_pack(df):
    """For people who don't know what they like yet: the top player at each trait."""
    rows = []
    used = set()
    for trait in TRAIT_NAMES:
        ranked = df.sort_values([trait, "PTS"], ascending=False)
        pick = ranked[~ranked["PLAYER_NAME"].isin(used)].iloc[0]
        used.add(pick["PLAYER_NAME"])
        rows.append({"Watch for": trait, "Player": pick["PLAYER_NAME"],
                     "Team": pick["TEAM_ABBREVIATION"], "What it means": TRAITS[trait],
                     "Highlights": highlight_url(pick["PLAYER_NAME"])})
    return pd.DataFrame(rows)
