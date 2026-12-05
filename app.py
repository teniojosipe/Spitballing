"""Fan Match - find NBA players you'll love to watch.

Run with:  streamlit run app.py
"""
import streamlit as st

from fanmatch import archetypes as arch
from fanmatch import matching as m
from fanmatch.traits import (CAREER, ONE_SEASON, THREE_YEAR, TRAITS, VIEWS, last_n_seasons,
                             load_players, pick_pool, season_choices)

st.set_page_config(page_title="Fan Match: Basketball", page_icon="🏀", layout="wide")


@st.cache_data
def get_raw():
    return load_players()


@st.cache_data
def get_pool(view, season):
    raw, _ = get_raw()
    return arch.score_archetypes(pick_pool(raw, view, season))


raw, source = get_raw()
COLS = {"PLAYER_NAME": "Player", "TEAM_ABBREVIATION": "Team", "POSITION": "Pos", "SEASON": "Season(s)"}
link = st.column_config.LinkColumn("Highlights", display_text="Watch ▶")

st.title("🏀 Fan Match: Basketball")
view_col, season_col = st.columns([2, 1])
with view_col:
    view = st.radio(
        "Which numbers should we use?", VIEWS, horizontal=True,
        help="3-year average smooths out one hot or injury-shortened season. "
             "Career compares everyone across every season you downloaded.",
    )
season = None
if view != CAREER:
    with season_col:
        season = st.selectbox("Season" if view == ONE_SEASON else "Ending with season",
                              season_choices(raw))
df = get_pool(view, season)
if view == CAREER:
    era = "career averages"
elif view == ONE_SEASON:
    era = f"the {season} season"
else:
    window = last_n_seasons(raw, season)
    era = f"averages over {', '.join(sorted(window))}"
st.caption(f"Matching against {len(df)} players from {era}. Data: {source}.")

quiz_tab, arch_tab, similar_tab, starter_tab, about_tab = st.tabs(
    ["Take the quiz", "Browse by archetype", "Players like...", "Not sure? Start here", "How it works"]
)

# ---------------------------------------------------------------- Quiz
with quiz_tab:
    st.subheader("Answer 6 quick questions")
    left, right = st.columns(2)
    with left:
        teams = sorted(df["TEAM_ABBREVIATION"].unique())
        hometown = st.selectbox("1. What's your hometown team?", ["No team"] + teams)
        excites = st.multiselect(
            "2. What gets you out of your seat? (pick any)",
            list(m.EXCITES_YOU), default=[list(m.EXCITES_YOU)[0]],
        )
        your_game = st.radio("3. How do you play (or would play)?", list(m.YOUR_GAME))
    with right:
        size = st.radio("4. How tall are you?", list(m.YOUR_SIZE), index=4)
        offense = st.slider("5. Offense or defense?", 0, 100, 60,
                            help="0 = I love defense, 100 = I only care about buckets")
        stars = st.slider("6. Superstars or hidden gems?", 0, 100, 60,
                          help="0 = show me underrated role players, 100 = give me the biggest names")

    weights = m.build_weights(excites, your_game, offense)
    results = m.match_players(
        df, weights, size=size,
        hometown=None if hometown == "No team" else hometown,
        star_power=stars,
    )

    st.subheader("Your top 10 players to watch")
    st.dataframe(
        results[["PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "Archetype", "SEASON", "Match", "Why", "Highlights"]]
        .rename(columns=COLS),
        column_config={"Highlights": link,
                       "Match": st.column_config.ProgressColumn("Match", min_value=0, max_value=100, format="%d")},
        hide_index=True, use_container_width=True,
    )
    with st.expander("What the quiz thinks you like"):
        st.bar_chart(weights, horizontal=True)

# ---------------------------------------------------------------- Archetypes
with arch_tab:
    st.subheader("Find players by the role they play")
    a1, a2 = st.columns([1, 2])
    with a1:
        group = st.radio("Position", list(arch.ARCHETYPES))
    with a2:
        archetype = st.selectbox("Archetype", list(arch.ARCHETYPES[group]))
        info = arch.ARCHETYPES[group][archetype]
        st.markdown(f"**{archetype}:** {info['desc']}")
        st.caption("Measured by: " + ", ".join(
            arch.FEATURES[k].lower() for k in sorted(info["recipe"], key=info["recipe"].get, reverse=True)
        ) + (". ⚠️ Rough guess: the box score doesn't capture this well yet." if info.get("approx") else "."))
    top = arch.top_for_archetype(df, group, archetype)
    if top.empty:
        st.info("No players in this position group for the numbers you picked.")
    else:
        top["Best fit"] = top["Archetype"]
        top["Highlights"] = top["PLAYER_NAME"].map(m.highlight_url)
        st.dataframe(
            top[["PLAYER_NAME", "TEAM_ABBREVIATION", "SEASON", "Fit", "Best fit", "Highlights"]]
            .rename(columns=COLS),
            column_config={"Highlights": link,
                           "Fit": st.column_config.ProgressColumn("Fit", min_value=0, max_value=100, format="%d"),
                           "Best fit": st.column_config.TextColumn(
                               "Their best-fit archetype", help="The archetype this player scores highest on overall.")},
            hide_index=True, use_container_width=True,
        )
        st.caption(f"Fit is a 0-100 score built from percentile ranks among {group.lower()} "
                   f"only, so it shows how well they fit this role compared with other {group.lower()}.")

# ---------------------------------------------------------------- Similar
with similar_tab:
    st.subheader("Find players similar to your favorite")
    names = sorted(df["PLAYER_NAME"])
    fav = st.selectbox("Pick a player", names, index=names.index("Stephen Curry") if "Stephen Curry" in names else 0)
    sim = m.similar_players(df, fav)
    c1, c2 = st.columns([2, 1])
    with c1:
        st.dataframe(
            sim[["PLAYER_NAME", "TEAM_ABBREVIATION", "POSITION", "Archetype", "SEASON", "Similarity", "Highlights"]]
            .rename(columns=COLS),
            column_config={"Highlights": link}, hide_index=True, use_container_width=True,
        )
    with c2:
        st.markdown(f"**{fav}'s trait profile**")
        st.bar_chart(df.loc[df["PLAYER_NAME"] == fav, list(TRAITS)].iloc[0], horizontal=True)

# ---------------------------------------------------------------- Starter pack
with starter_tab:
    st.subheader("Don't know what you like yet? Watch one of each.")
    st.write("Here's the best player in the dataset at each part of the game. "
             "Watch a few highlight reels and notice which ones you keep rewatching, "
             "then take the quiz.")
    st.dataframe(m.starter_pack(df), column_config={"Highlights": link},
                 hide_index=True, use_container_width=True)

# ---------------------------------------------------------------- About
with about_tab:
    st.subheader("How the matching works")
    st.markdown(
        "Every player gets a score from 0 to 100 on each trait below. A score of 90 "
        "means they're better at it than 90% of players here.\n\n"
        + "\n".join(f"- **{t}**: {d}" for t, d in TRAITS.items())
        + "\n\nYour quiz answers decide how much each trait matters to you. Your match "
        "score mixes how well a player's game fits those traits (65%), whether they're a "
        "star or a hidden gem (20%), and whether their size fits yours (15%). Your "
        "hometown team gets a small bonus.\n\n"
        "**Players like...** compares the *shape* of players' games, so a role-player "
        "version of a superstar can still show up as similar.\n\n"
        "**Archetypes** come from `fanmatch/archetypes.py`. Each one is a recipe of stats "
        "per 36 minutes, compared only against players at the same position (guards, "
        "wings/forwards, bigs). A player's archetype tag is the one they fit best. Ones "
        "marked as a rough guess (transition, switchability) aren't really visible in "
        "box-score stats.\n\n"
        "**3-year average, single season or career:** traits are always compared against "
        "the players in the pool you picked at the top. The 3-year average combines each "
        "player's last 3 seasons, weighted by games played, and needs 82+ games in total. "
        "In career mode, players from different eras are "
        "compared directly, so older players can look like weaker shooters simply "
        "because teams took fewer threes back then. Career mode only includes players "
        "with 150+ games."
    )
