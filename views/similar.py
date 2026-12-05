import streamlit as st

from fanmatch import matching as m
from fanmatch import ui
from fanmatch.traits import TRAITS

df = st.session_state["pool"]

st.title("Similar players")
names = sorted(df["PLAYER_NAME"])
default = st.session_state.get("profile_player", "Stephen Curry")
fav = st.selectbox("Pick a player you like", names,
                   index=names.index(default) if default in names else 0)

row = df[df["PLAYER_NAME"] == fav].iloc[0]
sim = m.similar_players(df, fav)

left, right = st.columns([1, 1.5], gap="large")
with left, st.container(border=True):
    st.markdown(f"### {fav}")
    ui.chips(row["TEAM_ABBREVIATION"], row["POSITION"], row["Archetype"])
    ui.bars({t: row[t] for t in TRAITS})
with right:
    ui.label(f"Plays most like {fav}")
    ui.player_table(sim, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "Similarity"],
                    key="sim_table", score_cols=["Similarity"])
