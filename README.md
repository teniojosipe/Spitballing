# Spitballing: Fan Match 🏀

Become a fan of any sport on demand. Tell it what you like (or how you play),
and it tells you which players to watch, with a highlight link for each.

This first version is **basketball only**. Soccer and the NFL come next.

## What it does

- **Take the quiz**: 6 questions (hometown team, what excites you, how you
  play, your height, offense vs. defense, superstars vs. hidden gems). You get
  your top 10 player matches, why each one matched, and a YouTube highlights link.
- **Players like...**: pick a favorite player and see the 10 most similar
  players, based on the shape of their game.
- **Not sure? Start here**: the best player at each part of the game, so you
  can watch a few and see what grabs you.

## Run it on your computer

You need Python 3.10 or newer. In a terminal:

```bash
git clone https://github.com/teniojosipe/Spitballing.git
cd Spitballing
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Your browser opens at http://localhost:8501.

## Use real, up-to-date stats

The app ships with `data/players_sample.csv`: 80 well-known players with
**approximate 2024-25 numbers typed in by hand**, so it works right away.
To pull the real numbers for every player from NBA.com:

```bash
python data/fetch_stats.py                         # 2025-26 season
python data/fetch_stats.py --seasons 2026-27       # or any season(s)
```

That saves `data/players.csv`, and the app uses it automatically from then on
(the caption at the top tells you which data it's using). NBA.com sometimes
blocks requests from cloud servers, so run this from your own computer.

## How the matching works

1. **Traits** (`fanmatch/traits.py`): raw stats become 10 traits scored 0-100
   as percentiles: Scoring, Three-point shooting, Efficiency, Getting to the
   rim, Playmaking, Ball security, Rebounding, Hustle, Rim protection,
   Perimeter defense. A 90 means "better than 90% of players here".
2. **Quiz** (`fanmatch/matching.py`): each answer adds weight to some traits.
   A player's match score is 65% how well their traits fit your weights, 20%
   star power vs. hidden gem, 15% size fit, plus a small hometown bonus.
3. **Similar players**: cosine similarity on the trait profiles, so it finds
   players who play *like* your favorite, not just players who are as good.

Want different results? The easiest knobs are the dictionaries at the top of
`fanmatch/matching.py` (`EXCITES_YOU`, `YOUR_GAME`, `YOUR_SIZE`).

## Run the tests

```bash
pip install pytest
pytest
```

## Ideas for next steps

- All-time players and teams (Basketball Reference season data).
- Must-watch classic games and big moments.
- Better traits from tracking data (drives, pace, defensive matchups).
- Soccer (FBref / StatsBomb open data) and NFL (nflverse) versions.
- Move from Streamlit to a real website once the matches feel right.
