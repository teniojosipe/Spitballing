import streamlit as st

from fanmatch import archetypes as arch
from fanmatch import ui

df = st.session_state["pool"]

st.title("Archetypes")
st.markdown('<div class="fm-muted">Find players by the role they play. Players are only '
            'compared with others at the same position.</div>', unsafe_allow_html=True)

group = st.segmented_control("Position", list(arch.ARCHETYPES), default="Guards",
                             label_visibility="collapsed") or "Guards"
names = list(arch.ARCHETYPES[group])
archetype = st.pills("Archetype", names, default=names[0], label_visibility="collapsed") or names[0]

info = arch.ARCHETYPES[group][archetype]
with st.container(border=True):
    st.markdown(f"### {archetype}")
    st.write(info["desc"])
    recipe = info["recipe"]
    ui.chips(*[arch.FEATURES[k].split(" (")[0] for k in sorted(recipe, key=recipe.get, reverse=True)])
    if info.get("approx"):
        st.caption("⚠️ Rough guess: box-score stats don't capture this role well yet.")

top = arch.top_for_archetype(df, group, archetype)
if top.empty:
    st.info("No players at this position for the numbers you picked.")
else:
    ui.label(f"Best fits · {st.session_state['era']}")
    top = top.rename(columns={"Archetype": "Best fit"})
    ui.player_table(top, ["PLAYER_NAME", "TEAM_ABBREVIATION", "Fit", "Best fit"],
                    key="arch_table", score_cols=["Fit"])
