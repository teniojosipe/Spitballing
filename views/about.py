import streamlit as st

from fanmatch.traits import TRAITS

st.title("How it works")
st.markdown(f"""
Data: {st.session_state['source']}. Change which numbers are used with the **Data** button at the top.

### Traits
Every player gets a score from 0 to 100 on each trait. A score of 90 means they're better
at it than 90% of players in the pool you picked. Colors run from blue (low) to orange (high).

""" + "\n".join(f"- **{t}**: {d}" for t, d in TRAITS.items()) + """

### Efficiency
Efficiency rewards scoring efficiently *on real volume*. It starts from points added over an
average shooter taking the same shots (true shooting % minus league average, times shot
attempts), then blends in shot volume (40%), so a backup big shooting 70% on five dunks a game
doesn't outrank a star shooting 62% on twenty shots. Change `VOLUME_WEIGHT` in
`fanmatch/traits.py` to tune it.

### The quiz
Your answers decide how much each trait matters to you. Your match score mixes how well a
player's game fits those traits (65%), whether they're a star or a hidden gem (20%), and
whether their size fits yours (15%). Your hometown team gets a small bonus.

### Archetypes
Each archetype is a recipe of stats per 36 minutes, compared only against players at the
same position (guards, wings/forwards, bigs). A player's archetype tag is the role where they
stand out most compared with other players at their position. Ones marked as a rough guess (transition, switchability) aren't really visible in
box-score stats. All the recipes are in `fanmatch/archetypes.py`.

### Similar players
Compares the player you pick with every player-season since 1996-97 (or just today's
players). Each stat is turned into a percentile *within its own season* and per 36 minutes,
so eras are compared fairly. Shot blocking, position/size and three-point volume count the
most. The score is 100 minus twice the average gap in percentile points: 90+ means near
twins (rare), 80+ clearly similar, 60-80 some overlap. Each player shows up once, with the
season that matched best, and the **Difference** column says where they differ most. The
weights are in `fanmatch/similarity.py`.

### 3-year average, single season or career
The 3-year average combines each player's last 3 seasons, weighted by games played, and needs
82+ games in total. In career mode, players from different eras are compared directly, so older
players can look like weaker shooters simply because teams took fewer threes back then. Career
mode only includes players with 150+ games.
""")
