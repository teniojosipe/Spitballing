"""The BallKnower API: serves the stats to the React site in web/.

Run with:   uvicorn api:app --reload
Then open:  http://localhost:8000  (after building the site with `npm run build` in web/)

Every endpoint takes `view` (3-year average / Single season / Career averages)
and `season`, the same choice as the Data button on the site.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ballknower import archetypes as arch
from ballknower import matching as m
from ballknower.hometown import CITIES, describe
from ballknower.similarity import SIM_FEATURES, players_like, season_profiles, target_profile
from ballknower.traits import (CAREER, ONE_SEASON, TRAITS, VIEWS, last_n_seasons, load_players,
                             pick_pool, season_choices)

app = FastAPI(title="BallKnower")
WEB = Path(__file__).parent / "web" / "dist"


# ---------------------------------------------------------------- data
@lru_cache
def raw():
    return load_players()


@lru_cache
def profiles():
    return season_profiles(raw()[0])


@lru_cache(maxsize=64)
def pool(view: str, season: str | None) -> pd.DataFrame:
    return arch.score_archetypes(pick_pool(raw()[0], view, season))


def resolve(view: str | None, season: str | None):
    """Fill in defaults and describe the choice, e.g. '3-year averages, 2022-23 to 2024-25'."""
    seasons = season_choices(raw()[0])
    view = view if view in VIEWS else VIEWS[0]
    season = season if season in seasons else seasons[0]
    if view == CAREER:
        return view, None, None, "career averages"
    if view == ONE_SEASON:
        return view, season, [season], f"the {season} season"
    window = sorted(last_n_seasons(raw()[0], season))
    return view, season, window, f"3-year averages, {window[0]} to {window[-1]}"


def records(df: pd.DataFrame, cols: list[str]) -> list[dict]:
    out = df[cols].copy()
    out["highlights"] = (df["Highlights"] if "Highlights" in df
                         else df["PLAYER_NAME"].map(m.highlight_url))
    out = out.rename(columns={"PLAYER_NAME": "name", "TEAM_ABBREVIATION": "team",
                              "POSITION": "pos", "SEASON": "season", "Archetype": "archetype"})
    return out.round(1).to_dict(orient="records")


def find(df: pd.DataFrame, name: str) -> pd.Series:
    rows = df[df["PLAYER_NAME"] == name]
    if rows.empty:
        raise HTTPException(404, f"{name} isn't in this view. Try Career.")
    return rows.iloc[0]


# ---------------------------------------------------------------- endpoints
@app.get("/api/meta")
def meta(view: str | None = None, season: str | None = None):
    view, season, _, era = resolve(view, season)
    df = pool(view, season)
    return {
        "source": raw()[1],
        "views": VIEWS,
        "seasons": season_choices(raw()[0]),
        "view": view, "season": season, "era": era,
        "players": sorted(df["PLAYER_NAME"]),
        "teams": sorted(df["TEAM_ABBREVIATION"].unique()),
        "cities": sorted(c.title() for c in CITIES if len(c) > 3),
        "traits": TRAITS,
        "quiz": {"excites": list(m.EXCITES_YOU), "your_game": list(m.YOUR_GAME),
                 "size": list(m.YOUR_SIZE)},
        "archetypes": {g: {n: {"desc": a["desc"], "approx": a.get("approx", False),
                               "measures": [arch.FEATURES[k].split(" (")[0]
                                            for k in sorted(a["recipe"], key=a["recipe"].get, reverse=True)]}
                           for n, a in group.items()}
                       for g, group in arch.ARCHETYPES.items()},
        "count": len(df),
    }


@app.get("/api/home")
def home(view: str | None = None, season: str | None = None):
    view, season, _, era = resolve(view, season)
    df = pool(view, season)
    top = df.sort_values("PTS", ascending=False)
    star = top.iloc[0]
    return {
        "era": era,
        "spotlight": {"name": star["PLAYER_NAME"], "team": star["TEAM_ABBREVIATION"],
                      "archetype": star["Archetype"], "pts": round(star["PTS"], 1),
                      "highlights": m.highlight_url(star["PLAYER_NAME"])},
        "top_scorers": records(top.head(6), ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "PTS", "AST", "REB"]),
        "count": len(df),
    }


class Quiz(BaseModel):
    view: str | None = None
    season: str | None = None
    hometown: str | None = None
    excites: list[str] = []
    your_game: str = "I don't really play"
    size: str = "Doesn't matter to me"
    offense: int = 60
    stars: int = 60


@app.post("/api/quiz")
def quiz(q: Quiz):
    view, season, _, era = resolve(q.view, q.season)
    df = pool(view, season)
    home = describe(q.hometown)  # "Austin, TX" -> nearest team(s)
    excites = [e for e in q.excites if e in m.EXCITES_YOU]
    weights = m.build_weights(excites, q.your_game if q.your_game in m.YOUR_GAME else "I don't really play",
                              q.offense)
    res = m.match_players(df, weights, size=q.size if q.size in m.YOUR_SIZE else "Doesn't matter to me",
                          hometown=home["teams"], star_power=q.stars)
    top = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)[:5]
    biggest = top[0][1]
    return {"era": era, "hometown": home,
            "results": records(res, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "Match", "Why"]),
            "likes": [{"trait": t, "value": round(v / biggest * 100)} for t, v in top]}


@app.get("/api/archetype")
def archetype(group: str, name: str, view: str | None = None, season: str | None = None):
    if name not in arch.ARCHETYPES.get(group, {}):
        raise HTTPException(404, "Unknown archetype")
    view, season, _, era = resolve(view, season)
    top = arch.top_for_archetype(pool(view, season), group, name)
    return {"era": era, "results": records(top, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "Fit"])}


@app.get("/api/similar")
def similar(name: str, scope: str = "history", top_n: int = 10,
            view: str | None = None, season: str | None = None):
    view, season, seasons, era = resolve(view, season)
    p = profiles()
    latest = season_choices(raw()[0])[0]
    sim = players_like(p, name, seasons=seasons, only_seasons=[latest] if scope == "today" else None,
                       top_n=min(top_n, 25))
    me = target_profile(p, name, seasons)
    return {
        "era": era,
        "range": f"{p['SEASON'].min()} to {latest}" if scope != "today" else latest,
        "profile": [{"label": lbl, "value": round(float(me[f]))}
                    for f, (lbl, _) in SIM_FEATURES.items() if f != "size" and pd.notna(me[f])],
        "results": records(sim, ["PLAYER_NAME", "SEASON", "TEAM_ABBREVIATION", "Similarity", "Difference"])
        if not sim.empty else [],
    }


@app.get("/api/player")
def player(name: str, view: str | None = None, season: str | None = None):
    view, season, _, era = resolve(view, season)
    row = find(pool(view, season), name)
    fits = {a: round(float(row[a])) for a in arch.ARCHETYPES[row["GROUP"]]}
    return {
        "era": era, "name": name, "team": row["TEAM_ABBREVIATION"], "pos": row["POSITION"],
        "group": row["GROUP"], "archetype": row["Archetype"], "season": row["SEASON"],
        "stats": {k: round(float(row[k]), 1) for k in ["PTS", "REB", "AST", "STL", "BLK", "GP"]},
        "traits": [{"label": t, "value": round(float(row[t]))} for t in TRAITS],
        "fits": [{"label": a, "value": v} for a, v in sorted(fits.items(), key=lambda kv: kv[1], reverse=True)],
        "highlights": m.highlight_url(name),
    }


@app.get("/api/starter")
def starter(view: str | None = None, season: str | None = None):
    view, season, _, era = resolve(view, season)
    pack = m.starter_pack(pool(view, season))
    return {"era": era, "results": [
        {"trait": r["Watch for"], "name": r["Player"], "team": r["Team"],
         "meaning": r["What it means"], "highlights": r["Highlights"]} for _, r in pack.iterrows()]}


# ---------------------------------------------------------------- the built site
if WEB.exists():
    app.mount("/assets", StaticFiles(directory=WEB / "assets"), name="assets")

    @app.get("/{path:path}")
    def site(path: str):
        file = WEB / path
        return FileResponse(file if path and file.is_file() else WEB / "index.html")
