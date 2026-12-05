from fanmatch import matching as m
from fanmatch.traits import TRAITS, load_with_traits

df, _ = load_with_traits()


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
