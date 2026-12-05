from fanmatch import matching as m
import pandas as pd

from fanmatch.traits import CAREER, TRAITS, career_averages, load_players, pick_pool, season_choices

raw, _ = load_players()
df = pick_pool(raw, season_choices(raw)[0])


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


def test_similar_players_excludes_self_and_finds_bigs():
    out = m.similar_players(df, "Rudy Gobert")
    assert "Rudy Gobert" not in out["PLAYER_NAME"].values
    assert (out.head(5)["POSITION"] == "C").sum() >= 3


def test_career_averages_weight_by_games():
    two_seasons = pd.DataFrame({
        "PLAYER_ID": [1, 1], "PLAYER_NAME": ["A", "A"], "TEAM_ABBREVIATION": ["X", "Y"],
        "POSITION": ["G", "G"], "AGE": [20, 21], "SEASON": ["2000-01", "2001-02"],
        "GP": [10, 30], "MIN": [20, 30], "PTS": [10, 20], "REB": [1, 1], "OREB": [0, 0],
        "AST": [1, 1], "STL": [1, 1], "BLK": [0, 0], "TOV": [1, 1], "FGA": [10, 10],
        "FG_PCT": [.5, .5], "FG3A": [2, 4], "FG3_PCT": [.5, .25], "FTA": [1, 1], "FT_PCT": [.8, .8],
    })
    c = career_averages(two_seasons).iloc[0]
    assert c["GP"] == 40
    assert c["PTS"] == (10 * 10 + 20 * 30) / 40
    assert c["TEAM_ABBREVIATION"] == "Y"
    assert c["SEASON"] == "2000-2002"
    # 3P%: (2*.5*10 + 4*.25*30) made / (2*10 + 4*30) attempted
    assert abs(c["FG3_PCT"] - 40 / 140) < 1e-9


def test_career_mode_runs():
    pool = pick_pool(raw, CAREER)
    assert not pool.empty
