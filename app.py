"""Fan Match - find NBA players you'll love to watch.

Run with:  streamlit run app.py

This file sets up the parts every page shares (theme, top navigation, the
data picker), then runs whichever page you're on. Each page lives in views/.
"""
import streamlit as st

from fanmatch import archetypes as arch
from fanmatch import ui
from fanmatch.similarity import season_profiles
from fanmatch.traits import (CAREER, ONE_SEASON, VIEWS, last_n_seasons, load_players,
                             pick_pool, season_choices)

st.set_page_config(page_title="Fan Match", page_icon="🏀", layout="wide")
ui.inject_css()


@st.cache_data
def get_raw():
    return load_players()


@st.cache_data
def get_profiles():
    raw, _ = get_raw()
    return season_profiles(raw)


@st.cache_data
def get_pool(view, season):
    raw, _ = get_raw()
    return arch.score_archetypes(pick_pool(raw, view, season))


pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/quiz.py", title="Quiz", icon=":material/quiz:"),
    st.Page("views/archetypes.py", title="Archetypes", icon=":material/category:"),
    st.Page("views/similar.py", title="Similar players", icon=":material/compare_arrows:"),
    st.Page("views/player.py", title="Players", icon=":material/person:"),
    st.Page("views/starter.py", title="Start here", icon=":material/play_circle:"),
    st.Page("views/about.py", title="How it works", icon=":material/info:"),
]
page = st.navigation(pages, position="top")

# ---- Brand + data picker (shown on every page)
raw, source = get_raw()
brand, picker = st.columns([3, 1], vertical_alignment="center")
with brand:
    st.markdown('<div class="fm-brand">🏀 fan<span>match</span></div>', unsafe_allow_html=True)
with picker:
    seasons = season_choices(raw)
    # Remember the picks across pages.
    st.session_state.setdefault("view", VIEWS[0])
    st.session_state.setdefault("season", seasons[0])
    view, season = st.session_state["view"], st.session_state["season"]
    short = "Career" if view == CAREER else f"{view} · {season}"
    with st.popover(f"Data: {short}", width="stretch"):
        view = st.radio("Which numbers?", VIEWS, index=VIEWS.index(view),
                        help="3-year average smooths out one hot or injury-shortened season.")
        if view != CAREER:
            season = st.selectbox("Season" if view == ONE_SEASON else "Ending with season",
                                  seasons, index=seasons.index(season) if season in seasons else 0)
        st.caption(f"Source: {source}")
        if (view, season) != (st.session_state["view"], st.session_state["season"]):
            st.session_state["view"], st.session_state["season"] = view, season
            st.rerun()

df = get_pool(view, season)
if view == CAREER:
    era = "career averages"
    view_seasons = None  # all of them
elif view == ONE_SEASON:
    era = f"the {season} season"
    view_seasons = [season]
else:
    window = sorted(last_n_seasons(raw, season))
    era = f"3-year averages, {window[0]} to {window[-1]}"
    view_seasons = window

# Pages read these.
st.session_state["pool"] = df
st.session_state["profiles"] = get_profiles()
st.session_state["view_seasons"] = view_seasons
st.session_state["latest_season"] = seasons[0]
st.session_state["era"] = era
st.session_state["source"] = source

page.run()
