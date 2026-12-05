import streamlit as st

from fanmatch import archetypes as arch
from fanmatch import matching as m
from fanmatch import ui
from fanmatch.similarity import players_like
from fanmatch.traits import TRAITS

df = st.session_state["pool"]

names = sorted(df["PLAYER_NAME"])
default = st.session_state.get("profile_player", names[0])
if default not in names:
    st.info(f"{default} isn't in the numbers you picked. Switch **Data** (top right) to "
            "Career, or pick a season they played, to see their profile.")
name = st.selectbox("Search players", names,
                    index=names.index(default) if default in names else 0)
st.session_state["profile_player"] = name
p = df[df["PLAYER_NAME"] == name].iloc[0]

# ---- Header card
with st.container(border=True):
    head, links = st.columns([3, 1], vertical_alignment="center")
    with head:
        st.markdown(f"## {name}")
        ui.chips(p["TEAM_ABBREVIATION"], {"G": "Guard", "F": "Wing / forward", "C": "Big"}.get(p["POSITION"]),
                 p["Archetype"], p["SEASON"])
    with links:
        st.link_button("Watch highlights ▶", m.highlight_url(name), width="stretch")
    stats = st.columns(6)
    for col, (label, key) in zip(stats, [("PTS", "PTS"), ("REB", "REB"), ("AST", "AST"),
                                         ("STL", "STL"), ("BLK", "BLK"), ("GP", "GP")]):
        col.metric(label, f"{p[key]:.1f}" if key != "GP" else f"{p[key]:.0f}")
st.caption(f"Per-game numbers, {st.session_state['era']}.")

left, right = st.columns(2, gap="large")
with left:
    ui.label("Playstyle traits (percentile)")
    ui.bars({t: p[t] for t in TRAITS})
with right:
    ui.label(f"Archetype fit among {p['GROUP'].lower()}")
    fits = {a: p[a] for a in arch.ARCHETYPES[p["GROUP"]]}
    ui.bars(dict(sorted(fits.items(), key=lambda kv: kv[1], reverse=True)))

ui.label(f"Players like {name} · all of history")
sim = players_like(st.session_state["profiles"], name, seasons=st.session_state["view_seasons"], top_n=5)
ui.player_table(sim, ["PLAYER_NAME", "SEASON", "TEAM_ABBREVIATION", "Similarity", "Difference"],
                key="profile_sim", score_cols=["Similarity"])
