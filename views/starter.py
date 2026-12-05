import streamlit as st

from fanmatch import matching as m
from fanmatch import ui

df = st.session_state["pool"]

st.title("Start here")
st.markdown('<div class="fm-muted">Don\'t know what you like yet? Here\'s the best player at each '
            'part of the game. Watch a few highlight reels, notice which ones you keep rewatching, '
            'then take the quiz.</div>', unsafe_allow_html=True)
st.write("")

pack = m.starter_pack(df)
for row in range(0, len(pack), 2):
    cols = st.columns(2)
    for col, (_, r) in zip(cols, pack.iloc[row:row + 2].iterrows()):
        with col, st.container(border=True):
            ui.label(r["Watch for"])
            st.markdown(f"### {r['Player']}")
            st.markdown(f'<div class="fm-muted">{r["Team"]} · {r["What it means"]}</div>',
                        unsafe_allow_html=True)
            a, b = st.columns(2)
            a.link_button("Watch ▶", r["Highlights"], width="stretch")
            if b.button("Profile", key=f"prof_{row}_{r['Player']}", width="stretch"):
                ui.open_profile(r["Player"])
