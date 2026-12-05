import streamlit as st

from fanmatch import ui

df = st.session_state["pool"]

st.markdown(f"""
<div class="fm-hero">
  <h1>Find your next favorite player.</h1>
  <p>Tell us what you love about basketball, or how you play it, and we'll tell you who to watch.</p>
  <div class="fm-stats">
    <div><b>{len(df)}</b><span>Players</span></div>
    <div><b>22</b><span>Archetypes</span></div>
    <div><b>10</b><span>Playstyle traits</span></div>
  </div>
</div>
""", unsafe_allow_html=True)

TOOLS = [
    ("views/quiz.py", ":material/quiz:", "Fan quiz",
     "Six questions, ten players you should start watching."),
    ("views/archetypes.py", ":material/category:", "Archetypes",
     "Lob threats, stretch bigs, primary ball handlers: browse players by role."),
    ("views/similar.py", ":material/compare_arrows:", "Similar players",
     "Love one player? Find the ones who play like them."),
    ("views/player.py", ":material/person:", "Player profiles",
     "Percentile traits, archetype fits and highlights for every player."),
    ("views/starter.py", ":material/play_circle:", "Start here",
     "New to basketball? Watch the best at each part of the game."),
    ("views/about.py", ":material/info:", "How it works",
     "What every number means and how the matching is done."),
]

ui.label("Tools")
for row in range(0, len(TOOLS), 3):
    cols = st.columns(3)
    for col, (page, icon, title, desc) in zip(cols, TOOLS[row:row + 3]):
        with col, st.container(border=True, height=135):
            st.page_link(page, label=f"**{title}**", icon=icon)
            st.markdown(f'<div class="fm-muted">{desc}</div>', unsafe_allow_html=True)

ui.label(f"Top scorers · {st.session_state['era']}")
top = df.sort_values("PTS", ascending=False).head(5)
ui.player_table(top, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Archetype", "PTS", "AST", "REB"],
                key="home_top")
