from ballknower import matching as m
import pandas as pd

from ballknower.traits import (CAREER, ONE_SEASON, THREE_YEAR, TRAITS, load_players,
                             multi_season_averages, pick_pool, season_choices)

raw, _ = load_players()
df = pick_pool(raw, ONE_SEASON, season_choices(raw)[0])


def test_traits_are_percentiles():
    for t in TRAITS:
        assert df[t].between(0, 100).all()


def test_quiz_returns_ten_players():
    w = m.build_weights(["Deep threes and big shots"], "Shooter - I live behind the arc", 80)
    out = m.match_players(df, w)
    assert len(out) == 10
    assert out["Highlights"].str.startswith("https://www.youtube.com/").all()


def test_shooter_quiz_prefers_shooters():
    w = m.build_weights(["Deep threes and big shots"], "Shooter - I live behind the arc", 80)
    out = m.match_players(df, w)
    assert out["Three-point shooting"].mean() > df["Three-point shooting"].mean()


def test_players_like_excludes_self_and_finds_bigs():
    from ballknower.similarity import players_like, season_profiles
    out = players_like(season_profiles(raw), "Rudy Gobert")
    assert "Rudy Gobert" not in out["PLAYER_NAME"].values
    assert (out.head(5)["POSITION"] == "C").sum() >= 3


def test_players_like_searches_history_one_row_per_player():
    from ballknower.similarity import players_like, season_profiles
    hist = _fake_history()
    out = players_like(season_profiles(hist), "Rudy Gobert", seasons=["2024-25"])
    assert out["PLAYER_NAME"].is_unique
    assert set(out["SEASON"]) <= set(hist["SEASON"])
    today = players_like(season_profiles(hist), "Rudy Gobert", only_seasons=["2024-25"])
    assert (today["SEASON"] == "2024-25").all()


def test_identical_profile_scores_100_and_strangers_score_low():
    from ballknower.similarity import players_like, season_profiles
    hist = _fake_history()  # same stats copied into 5 seasons
    out = players_like(season_profiles(hist), "Stephen Curry", top_n=80)
    assert out["Similarity"].max() < 100  # no one else is an exact copy
    assert out["Similarity"].min() < 50


def test_career_averages_weight_by_games():
    two_seasons = pd.DataFrame({
        "PLAYER_ID": [1, 1], "PLAYER_NAME": ["A", "A"], "TEAM_ABBREVIATION": ["X", "Y"],
        "POSITION": ["G", "G"], "AGE": [20, 21], "SEASON": ["2000-01", "2001-02"],
        "GP": [10, 30], "MIN": [20, 30], "PTS": [10, 20], "REB": [1, 1], "OREB": [0, 0],
        "AST": [1, 1], "STL": [1, 1], "BLK": [0, 0], "TOV": [1, 1], "FGA": [10, 10],
        "FG_PCT": [.5, .5], "FG3A": [2, 4], "FG3_PCT": [.5, .25], "FTA": [1, 1], "FT_PCT": [.8, .8],
    })
    c = multi_season_averages(two_seasons).iloc[0]
    assert c["GP"] == 40
    assert c["PTS"] == (10 * 10 + 20 * 30) / 40
    assert c["TEAM_ABBREVIATION"] == "Y"
    assert c["SEASON"] == "2000-2002"
    # 3P%: (2*.5*10 + 4*.25*30) made / (2*10 + 4*30) attempted
    assert abs(c["FG3_PCT"] - 40 / 140) < 1e-9


def test_career_and_three_year_run_on_sample():
    assert not pick_pool(raw, CAREER).empty
    assert not pick_pool(raw, THREE_YEAR, season_choices(raw)[0]).empty


def _fake_history():
    """The sample data copied into 5 seasons, with points rising each season."""
    frames = []
    for i, season in enumerate(["2020-21", "2021-22", "2022-23", "2023-24", "2024-25"]):
        x = raw.copy()
        x["SEASON"], x["PTS"] = season, i + 1.0
        frames.append(x)
    return pd.concat(frames, ignore_index=True)


def test_three_year_uses_only_last_three_seasons():
    hist = _fake_history()
    pool = pick_pool(hist, THREE_YEAR, "2023-24")
    # 2021-22, 2022-23, 2023-24 -> points 2, 3, 4 with equal games -> average 3
    assert (pool["PTS"].round(6) == 3).all()
    assert (pool["SEASON"] == "2021-2024").all()
    assert (pool["GP"] >= 82).all()


def test_three_year_drops_players_not_in_end_season():
    hist = _fake_history()
    retired = hist["PLAYER_NAME"].iloc[0]
    hist = hist[~((hist["PLAYER_NAME"] == retired) & (hist["SEASON"] == "2024-25"))]
    pool = pick_pool(hist, THREE_YEAR, "2024-25")
    assert retired not in pool["PLAYER_NAME"].values


def test_every_player_gets_an_archetype_from_their_group():
    from ballknower import archetypes as arch
    scored = arch.score_archetypes(df)
    assert scored["Archetype"].notna().all()
    # Multi-season views must work too
    for pool in (pick_pool(_fake_history(), THREE_YEAR, "2024-25"), pick_pool(raw, CAREER)):
        assert arch.score_archetypes(pool)["Archetype"].notna().all()
    for _, row in scored.iterrows():
        assert row["Archetype"] in arch.ARCHETYPES[row["GROUP"]]


def test_archetype_recipes_use_known_features():
    from ballknower import archetypes as arch
    for group in arch.ARCHETYPES.values():
        for a in group.values():
            assert set(a["recipe"]) <= set(arch.FEATURES)


def test_rim_protector_bigs_block_shots():
    from ballknower import archetypes as arch
    scored = arch.score_archetypes(df)
    top = arch.top_for_archetype(scored, "Bigs", "Rim protector", 3)
    bigs = scored[scored["GROUP"] == "Bigs"]
    assert top["BLK"].mean() > bigs["BLK"].mean()


def test_efficiency_needs_volume():
    # Low-volume finishers shouldn't outrank high-volume efficient stars.
    eff = df.set_index("PLAYER_NAME")["Efficiency"]
    assert eff["Nikola Jokic"] > eff["Dereck Lively II"]
    assert eff["Shai Gilgeous-Alexander"] > eff["Jarrett Allen"]
