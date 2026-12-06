"""Position-specific player archetypes.

Everything you'd want to tweak lives in two places in this file:

  FEATURES   - the building blocks, each scored 0-100 *within a position group*
               (so "best shot-blocking guard" means best among guards).
  ARCHETYPES - each archetype is a recipe: which features matter and how much.

A player's archetype score is the weighted average of the features in its
recipe. Their archetype tag is whichever archetype they score highest on.

These are built from box-score stats only (points, assists, steals, etc.).
Archetypes marked approx=True are about things the box score doesn't really
capture (like fast breaks), so treat those as rough guesses for now.
"""
import pandas as pd

from .traits import efficiency_on_volume

POSITION_GROUPS = {"Guards": "G", "Wings / forwards": "F", "Bigs": "C"}

# Feature name -> what it means (shown in the app).
FEATURES = {
    "usage": "Uses lots of possessions (shots, free throws, turnovers)",
    "low_usage": "Doesn't need the ball to be useful",
    "mid_usage": "Handles the ball some, but isn't the main option",
    "assists": "Assists",
    "low_assists": "Scores off others' passes rather than creating",
    "ast_to": "Assists per turnover",
    "care": "Few turnovers for how much they handle it",
    "points": "Points",
    "efficiency": "Efficient scoring on real volume",
    "fg_pct": "Field goal %",
    "three_volume": "Three-point attempts",
    "three_pct": "Three-point %",
    "no_threes": "Lives inside the arc",
    "free_throws": "Free-throw attempts (pressure on the rim)",
    "steals": "Steals",
    "blocks": "Blocks",
    "def_range": "Gets both steals and blocks (guards and protects)",
    "rebounds": "Rebounds",
    "off_rebounds": "Offensive rebounds",
}

# Each archetype: what it is, the feature recipe, and whether it's a rough guess.
_GUARD_WING_COMMON = {
    "Primary ball handler": dict(
        desc="Runs the offense and creates for himself and others.",
        recipe={"usage": 2, "assists": 2, "points": 1}),
    "Secondary initiator": dict(
        desc="Can run a set and make the next pass without being the main option.",
        recipe={"mid_usage": 1.5, "assists": 1, "ast_to": 1, "efficiency": 0.5}),
    "Defensive playmaker": dict(
        desc="Creates turnovers and blocks: makes plays on defense.",
        recipe={"steals": 2, "blocks": 1}),
    "Dynamic off-ball threat": dict(
        desc="Scores without the ball: spot-up threes, cuts, relocating.",
        recipe={"three_volume": 1.5, "three_pct": 1, "efficiency": 1, "low_assists": 1}),
    "Transition heavy": dict(
        desc="Thrives in the open floor: forces turnovers and attacks before the defense sets.",
        recipe={"steals": 1.5, "free_throws": 1, "points": 0.5, "no_threes": 0.5},
        approx=True),
    "Rim protector": dict(
        desc="Unusually good shot blocker for his position.",
        recipe={"blocks": 2.5, "rebounds": 1}),
    "Switchable / defensive versatility": dict(
        desc="Can guard different kinds of players: gets steals *and* blocks, and rebounds.",
        recipe={"def_range": 2, "rebounds": 1}, approx=True),
}

ARCHETYPES = {
    "Guards": {
        **_GUARD_WING_COMMON,
        "Possession winner": dict(
            desc="Wins extra possessions: rarely turns it over and crashes the offensive glass.",
            recipe={"care": 1.5, "off_rebounds": 1.5, "steals": 0.5}),
    },
    "Wings / forwards": {
        **_GUARD_WING_COMMON,
        "Vertical spacer": dict(
            desc="Athletic finisher who stretches the defense toward the rim (lobs, cuts, dunks).",
            recipe={"fg_pct": 1.5, "no_threes": 1, "off_rebounds": 1, "blocks": 0.5, "low_usage": 0.5}),
    },
    "Bigs": {
        "Offensive hub": dict(
            desc="Big man the offense runs through: passes and scores from the post or elbow.",
            recipe={"assists": 2, "usage": 1, "points": 1}),
        "Stretch big": dict(
            desc="Big who pulls his defender out to the three-point line.",
            recipe={"three_volume": 2, "three_pct": 1}),
        "Vertical spacer / lob threat": dict(
            desc="Rolls hard and finishes above the rim.",
            recipe={"fg_pct": 2, "no_threes": 1, "off_rebounds": 1, "low_usage": 0.5}),
        "Switchable / defensive versatility": dict(
            desc="Mobile big who can guard on the perimeter as well as protect the rim.",
            recipe={"def_range": 2, "steals": 1}, approx=True),
        "Rim protector": dict(
            desc="Anchors the defense at the rim.",
            recipe={"blocks": 3, "rebounds": 1}),
        "Possession winner": dict(
            desc="Extra possessions: offensive rebounds and very few turnovers.",
            recipe={"off_rebounds": 2, "care": 1.5}),
    },
}


def group_of(position: str) -> str:
    for group, letter in POSITION_GROUPS.items():
        if position == letter:
            return group
    return "Wings / forwards"


def _pct(s: pd.Series) -> pd.Series:
    return s.rank(pct=True) * 100


def _features(g: pd.DataFrame) -> pd.DataFrame:
    """Raw building blocks for one position group, as 0-100 percentiles.

    Counting stats are per 36 minutes, so a bench player who blocks a ton of
    shots in 18 minutes still counts as a shot blocker.
    """
    eff = efficiency_on_volume(g)  # per game, so volume counts
    g = g.copy()
    per36 = 36 / g["MIN"].clip(lower=1)
    for col in ["PTS", "REB", "OREB", "AST", "STL", "BLK", "TOV", "FGA", "FG3A", "FTA"]:
        g[col] = g[col] * per36
    usage = g["FGA"] + 0.44 * g["FTA"] + g["TOV"]
    f = pd.DataFrame(index=g.index)
    f["usage"] = _pct(usage)
    f["low_usage"] = 100 - f["usage"]
    f["mid_usage"] = 100 - (f["usage"] - 60).abs() * 2  # peaks a bit above average
    f["assists"] = _pct(g["AST"])
    f["low_assists"] = 100 - f["assists"]
    f["ast_to"] = _pct(g["AST"] / g["TOV"].clip(lower=0.5))
    f["care"] = 100 - _pct(g["TOV"] / usage.clip(lower=1))
    f["points"] = _pct(g["PTS"])
    f["efficiency"] = _pct(eff)
    f["fg_pct"] = _pct(g["FG_PCT"])
    f["three_volume"] = _pct(g["FG3A"])
    f["three_pct"] = _pct(g["FG3_PCT"].where(g["FG3A"] >= 1.5, 0))
    f["no_threes"] = 100 - f["three_volume"]
    f["free_throws"] = _pct(g["FTA"])
    f["steals"] = _pct(g["STL"])
    f["blocks"] = _pct(g["BLK"])
    f["def_range"] = pd.concat([f["steals"], f["blocks"]], axis=1).min(axis=1)
    f["rebounds"] = _pct(g["REB"])
    f["off_rebounds"] = _pct(g["OREB"])
    return f.clip(0, 100)


def score_archetypes(df: pd.DataFrame) -> pd.DataFrame:
    """Add GROUP, one score column per archetype (blank if not in the player's
    group), plus Archetype (the role they stand out in most) to the player table."""
    df = df.copy()
    df["GROUP"] = df["POSITION"].map(group_of)
    scores = []
    for group, archetypes in ARCHETYPES.items():
        g = df[df["GROUP"] == group]
        if g.empty:
            continue
        f = _features(g)
        s = pd.DataFrame(index=g.index)
        for name, a in archetypes.items():
            w = pd.Series(a["recipe"])
            s[name] = (f[w.index] * w).sum(axis=1) / w.sum()
        # Tag = the archetype where they stand out most compared with other
        # players at their position (so a guard with decent blocks isn't
        # tagged "Rim protector" just because every guard scores low there).
        z = (s - s.mean()) / s.std().replace(0, 1)
        s["Archetype"] = z.idxmax(axis=1)
        scores.append(s)
    return df.join(pd.concat(scores)) if scores else df


def why_archetype(row: pd.Series, group: str, archetype: str, n: int = 2) -> str:
    """Short reason a player fits, e.g. 'Blocks, Rebounds'."""
    recipe = ARCHETYPES[group][archetype]["recipe"]
    return ", ".join(FEATURES[k].split(" (")[0] for k in sorted(recipe, key=recipe.get, reverse=True)[:n])


def top_for_archetype(df: pd.DataFrame, group: str, archetype: str, n: int = 15) -> pd.DataFrame:
    out = df[df["GROUP"] == group].sort_values(archetype, ascending=False).head(n).copy()
    out["Fit"] = out[archetype].round(0)
    return out
