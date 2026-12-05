import streamlit as st

from fanmatch import ui
from fanmatch.similarity import SIM_FEATURES, players_like, target_profile

df = st.session_state["pool"]
profiles = st.session_state["profiles"]
seasons = st.session_state["view_seasons"]
latest = st.session_state["latest_season"]
first = profiles["SEASON"].min()

st.title("Similar players")
names = sorted(df["PLAYER_NAME"])
default = st.session_state.get("profile_player", "Stephen Curry")
c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
with c1:
    fav = st.selectbox("Pick a player you like", names,
                       index=names.index(default) if default in names else 0)
with c2:
    scope = st.segmented_control("Compare against", ["All of history", "Today's players"],
                                 default="All of history") or "All of history"

row = df[df["PLAYER_NAME"] == fav].iloc[0]
only = [latest] if scope == "Today's players" else None
sim = players_like(profiles, fav, seasons=seasons, only_seasons=only)

left, right = st.columns([1, 1.7], gap="large")
with left, st.container(border=True):
    st.markdown(f"### {fav}")
    ui.chips(row["TEAM_ABBREVIATION"], row["POSITION"], row["Archetype"], row["SEASON"])
    ui.label("Profile used for matching")
    me = target_profile(profiles, fav, seasons)
    ui.bars({label: me[f] for f, (label, _) in SIM_FEATURES.items() if f != "size"})
with right:
    where = (f"every season from {first} to {latest}" if only is None
             else f"the {latest} season")
    ui.label(f"Plays most like {fav} · {where}")
    if sim.empty:
        st.info("No one to compare with yet.")
    else:
        ui.player_table(sim, ["PLAYER_NAME", "SEASON", "TEAM_ABBREVIATION", "Similarity", "Difference"],
                        key=f"sim_table_{scope}", score_cols=["Similarity"])
    st.caption("Each player appears once, with the season that matched best. "
               "90+ = near twins (rare), 80+ = clearly similar, 60-80 = some overlap. "
               "Stats are compared within each season, so different eras are compared fairly.")
