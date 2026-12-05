"""Shared look-and-feel for every page: CSS, colors, cards and tables."""
import streamlit as st

from . import matching as m

CSS = """
<style>
/* tighter page, more like a stats site */
.block-container {padding-top: 4.2rem; max-width: 1250px;}
h1, h2, h3 {letter-spacing: -0.02em;}
/* brand */
.fm-brand {font-weight: 800; font-size: 1.35rem; letter-spacing: -0.03em;}
.fm-brand span {color: #f26b38;}
/* hero */
.fm-hero {padding: 2.2rem 2rem; border-radius: 16px; margin-bottom: 1.2rem;
  background: radial-gradient(circle at 85% 20%, rgba(242,107,56,.35), transparent 45%),
              linear-gradient(135deg, #1b212c 0%, #141922 100%);
  border: 1px solid #262e3d;}
.fm-hero h1 {font-size: 2.6rem; margin: 0 0 .4rem 0;}
.fm-hero p {color: #9aa4b5; font-size: 1.1rem; margin: 0;}
.fm-stats {display: flex; gap: 2.2rem; margin-top: 1.4rem;}
.fm-stats b {display: block; font-size: 1.6rem; color: #fff;}
.fm-stats span {color: #7d879a; font-size: .8rem; text-transform: uppercase; letter-spacing: .08em;}
/* small uppercase section labels */
.fm-label {color: #7d879a; font-size: .75rem; text-transform: uppercase;
  letter-spacing: .1em; margin: 1.2rem 0 .4rem 0; font-weight: 600;}
/* bordered containers look like cards */
div[data-testid="stVerticalBlockBorderWrapper"] {background: #1b212c; border-color: #262e3d !important;
  border-radius: 14px;}
/* percentile bars */
.fm-bar {display: grid; grid-template-columns: 150px 1fr 38px; align-items: center;
  gap: .6rem; margin: .28rem 0; font-size: .9rem;}
.fm-bar .track {background: #262e3d; border-radius: 6px; height: 10px; overflow: hidden;}
.fm-bar .fill {height: 100%; border-radius: 6px;}
.fm-bar .num {font-weight: 700; text-align: right;}
.fm-chip {display: inline-block; padding: .15rem .6rem; border-radius: 999px; font-size: .8rem;
  background: rgba(242,107,56,.15); color: #f9a07c; border: 1px solid rgba(242,107,56,.35);
  margin-right: .35rem;}
.fm-muted {color: #7d879a; font-size: .85rem;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def pct_color(v: float) -> str:
    """Blue for low percentiles, grey in the middle, orange-red for high ones."""
    v = max(0.0, min(100.0, float(v))) / 100
    lo, mid, hi = (59, 111, 214), (110, 118, 135), (242, 90, 56)
    a, b, t = (lo, mid, v / 0.5) if v < 0.5 else (mid, hi, (v - 0.5) / 0.5)
    r, g, bl = (round(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return f"rgb({r},{g},{bl})"


def label(text: str):
    st.markdown(f'<div class="fm-label">{text}</div>', unsafe_allow_html=True)


def bars(values: dict):
    """Horizontal percentile bars, e.g. {'Scoring': 91, 'Rebounding': 40}."""
    rows = "".join(
        f'<div class="fm-bar"><div>{k}</div><div class="track"><div class="fill" '
        f'style="width:{v:.0f}%;background:{pct_color(v)}"></div></div>'
        f'<div class="num" style="color:{pct_color(v)}">{v:.0f}</div></div>'
        for k, v in values.items()
    )
    st.markdown(rows, unsafe_allow_html=True)


def chips(*texts):
    st.markdown("".join(f'<span class="fm-chip">{t}</span>' for t in texts if t),
                unsafe_allow_html=True)


COLS = {"PLAYER_NAME": "Player", "TEAM_ABBREVIATION": "Team", "POSITION": "Pos",
        "SEASON": "Season(s)", "Archetype": "Archetype"}


def player_table(df, columns, key, score_cols=(), color_cols=()):
    """A table of players. Click a row to open that player's profile.

    score_cols: shown as orange progress bars (0-100).
    color_cols: 0-100 numbers colored blue (low) to red (high).
    """
    out = df[columns].copy()
    out["Highlights"] = (df["Highlights"] if "Highlights" in df
                         else df["PLAYER_NAME"].map(m.highlight_url))
    out = out.rename(columns=COLS).reset_index(drop=True)
    styled = out.style.format(precision=0)
    for c in color_cols:
        styled = styled.map(lambda v: f"color: {pct_color(v)}; font-weight: 700", subset=[c])
    config = {"Highlights": st.column_config.LinkColumn("Highlights", display_text="Watch ▶")}
    for c in score_cols:
        config[c] = st.column_config.ProgressColumn(c, min_value=0, max_value=100, format="%d")
    event = st.dataframe(styled, column_config=config, hide_index=True, width="stretch",
                         on_select="rerun", selection_mode="single-row", key=key)
    st.caption("Click a row to open the player's profile.")
    rows = event.selection.rows
    if rows:
        open_profile(out.loc[rows[0], "Player"])


def open_profile(name: str):
    st.session_state["profile_player"] = name
    st.switch_page("views/player.py")
