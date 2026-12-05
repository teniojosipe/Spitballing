import streamlit as st

from fanmatch import matching as m
from fanmatch import ui

df = st.session_state["pool"]

st.title("Fan quiz")
st.markdown('<div class="fm-muted">Answer six questions. Your matches update as you go.</div>',
            unsafe_allow_html=True)

left, right = st.columns([1, 1.7], gap="large")
with left, st.container(border=True):
    teams = sorted(df["TEAM_ABBREVIATION"].unique())
    hometown = st.selectbox("1. Hometown team", ["No team"] + teams)
    excites = st.multiselect("2. What gets you out of your seat?", list(m.EXCITES_YOU),
                             default=[list(m.EXCITES_YOU)[0]])
    your_game = st.selectbox("3. How do you play (or would play)?", list(m.YOUR_GAME))
    size = st.selectbox("4. How tall are you?", list(m.YOUR_SIZE), index=4)
    offense = st.slider("5. Defense ⟷ Offense", 0, 100, 60)
    stars = st.slider("6. Hidden gems ⟷ Superstars", 0, 100, 60)

weights = m.build_weights(excites, your_game, offense)
results = m.match_players(df, weights, size=size,
                          hometown=None if hometown == "No team" else hometown,
                          star_power=stars)

with right:
    ui.label(f"Your top 10 · {st.session_state['era']}")
    ui.player_table(results, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "Match", "Why"],
                    key="quiz_results", score_cols=["Match"])
    ui.label("What the quiz thinks you like")
    top = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)
    biggest = top[0][1]
    ui.bars({k: v / biggest * 100 for k, v in top[:5]})
