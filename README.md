# Spitballing: Fan Match 🏀

Become a fan of any sport on demand. Tell it what you like (or how you play),
and it tells you which players to watch, with a highlight link for each.

This first version is **basketball only**. Soccer and the NFL come next.

## What it does

A website in the style of the Meadow Journal template: a frosted board
floating over a basketball court, periwinkle panels, olive and bark cards,
pill navigation and the Outfit font. Pages:

- **Home**: hello panel with a live clock, a player spotlight, tool cards and top scorers.
- **Quiz**: 6 questions (hometown team, what excites you, how you play, your
  height, offense vs. defense, superstars vs. hidden gems). Your top 10
  update as you answer.
- **Archetypes**: pick guards, wings/forwards or bigs, then a role (primary
  ball handler, stretch big, rim protector...) and see who fits it best.
- **Similar**: pick a favorite and find who played most like them, across every
  season since 1996-97 or just today's players.
- **Players**: a profile for every player with percentile bars, archetype fits,
  similar players and highlights.
- **Start here**: the best player at each part of the game, for brand-new fans.
- **How it works**: what all the numbers mean.

Click any player's name to open their profile. The **data** button in the top
bar switches between 3-year averages, a single season, and career.

### How it's built

- `fanmatch/`: the Python stats logic (traits, quiz matching, archetypes, similarity).
- `api.py`: a small Python web server (FastAPI) that answers the website's
  questions using `fanmatch/`, and also serves the built website.
- `web/`: the website itself (React + TypeScript). Pages are in `web/src/pages/`,
  shared pieces in `web/src/components/`, all the styling in `web/src/styles.css`,
  and the colors in `web/src/theme.ts`.

## Run it on your computer

You need **Python 3.10+** and **Node.js 20+** (download Node from https://nodejs.org).

First time only, in a terminal from the `Spitballing` folder:

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd web
npm install
npm run build
cd ..
```

Then, every time:

```bash
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
uvicorn api:app
```

Open http://localhost:8000.

After you change anything in `web/`, run `npm run build` in `web/` again.

### Editing the website with live reload

If you're changing the website a lot, run two terminals instead:

```bash
uvicorn api:app --reload          # terminal 1, from the Spitballing folder
cd web && npm run dev             # terminal 2
```

and open http://localhost:5173. Changes show up as soon as you save.

### Changing the look

- Colors: `web/src/theme.ts` (and the matching variables at the top of `web/src/styles.css`).
- Background: set `BACKDROP_IMAGE` in `web/src/theme.ts` to a photo URL to use
  a photo instead of the drawn court.

## Use real NBA stats (every season since 1996-97)

The app ships with `data/players_sample.csv`: 80 well-known players with
**approximate 2024-25 numbers typed in by hand**, so it works right away.
To download the real numbers for every player in every season from NBA.com,
run this from the `Spitballing` folder (with your `.venv` turned on):

```bash
python data/fetch_stats.py --all
```

That's about 30 seasons with a short pause between each, so it takes a few
minutes. If it stops partway (NBA.com sometimes times out), run the same
command again: seasons it already saved in `data/seasons/` are skipped.

Other options:

```bash
python data/fetch_stats.py                            # just the current season
python data/fetch_stats.py --seasons 2015-16 2016-17  # specific seasons
python data/fetch_stats.py --all --refresh            # re-download everything
```

The result is saved to `data/players.csv`, and the app uses it automatically
the next time you start it (`uvicorn api:app`). With the **data** button at
the top of the site, choose which numbers to use:

- **3-year average** (the default): each player's last 3 seasons ending with
  the season you pick, weighted by games played, so one hot or
  injury-shortened year doesn't skew things. Players need 82+ games across
  those 3 seasons, and must have played in the season you picked.
- **Single season**: just one season.
- **Career averages**: everyone across every season you downloaded (150+ games).

1996-97 is as far back as NBA.com's season stats go. NBA.com sometimes blocks
requests from cloud servers, so run this on your own computer.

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

## Credits

The look is adapted from the
[Meadow Journal template](https://kedhar-components.pages.dev/#meadow-journal-template)
by Kedhareswer Naidu (MIT license).
