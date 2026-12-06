"""Turn a hometown ("Chicago", "Austin, TX", "Ohio") into the nearest NBA team(s).

No internet lookups: it uses a built-in list of NBA arenas, US states,
Canadian provinces and big cities. If a place isn't recognized, the quiz
just skips the hometown bonus.

To add a city, put it in CITIES with its latitude and longitude.
"""
import math
import re

# abbreviation -> (team name, latitude, longitude of the arena)
TEAMS = {
    "ATL": ("Atlanta Hawks", 33.76, -84.40), "BOS": ("Boston Celtics", 42.37, -71.06),
    "BKN": ("Brooklyn Nets", 40.68, -73.97), "CHA": ("Charlotte Hornets", 35.23, -80.84),
    "CHI": ("Chicago Bulls", 41.88, -87.67), "CLE": ("Cleveland Cavaliers", 41.50, -81.69),
    "DAL": ("Dallas Mavericks", 32.79, -96.81), "DEN": ("Denver Nuggets", 39.75, -105.01),
    "DET": ("Detroit Pistons", 42.34, -83.06), "GSW": ("Golden State Warriors", 37.77, -122.39),
    "HOU": ("Houston Rockets", 29.75, -95.36), "IND": ("Indiana Pacers", 39.76, -86.16),
    "LAC": ("LA Clippers", 33.94, -118.34), "LAL": ("Los Angeles Lakers", 34.04, -118.27),
    "MEM": ("Memphis Grizzlies", 35.14, -90.05), "MIA": ("Miami Heat", 25.78, -80.19),
    "MIL": ("Milwaukee Bucks", 43.05, -87.92), "MIN": ("Minnesota Timberwolves", 44.98, -93.28),
    "NOP": ("New Orleans Pelicans", 29.95, -90.08), "NYK": ("New York Knicks", 40.75, -73.99),
    "OKC": ("Oklahoma City Thunder", 35.46, -97.52), "ORL": ("Orlando Magic", 28.54, -81.38),
    "PHI": ("Philadelphia 76ers", 39.90, -75.17), "PHX": ("Phoenix Suns", 33.45, -112.07),
    "POR": ("Portland Trail Blazers", 45.53, -122.67), "SAC": ("Sacramento Kings", 38.58, -121.50),
    "SAS": ("San Antonio Spurs", 29.43, -98.44), "TOR": ("Toronto Raptors", 43.64, -79.38),
    "UTA": ("Utah Jazz", 40.77, -111.90), "WAS": ("Washington Wizards", 38.90, -77.02),
}

# Rough center of each state / province: (full name, latitude, longitude)
REGIONS = {
    "AL": ("alabama", 32.8, -86.8), "AK": ("alaska", 61.4, -150.0), "AZ": ("arizona", 34.2, -111.7),
    "AR": ("arkansas", 34.9, -92.4), "CA": ("california", 36.8, -119.4), "CO": ("colorado", 39.0, -105.5),
    "CT": ("connecticut", 41.6, -72.7), "DE": ("delaware", 39.0, -75.5), "DC": ("district of columbia", 38.9, -77.0),
    "FL": ("florida", 28.6, -82.4), "GA": ("georgia", 32.7, -83.4), "HI": ("hawaii", 21.3, -157.8),
    "ID": ("idaho", 44.1, -114.7), "IL": ("illinois", 40.0, -89.2), "IN": ("indiana", 39.9, -86.3),
    "IA": ("iowa", 42.0, -93.5), "KS": ("kansas", 38.5, -98.4), "KY": ("kentucky", 37.5, -85.3),
    "LA": ("louisiana", 31.0, -92.0), "ME": ("maine", 45.3, -69.2), "MD": ("maryland", 39.0, -76.8),
    "MA": ("massachusetts", 42.3, -71.8), "MI": ("michigan", 43.3, -84.5), "MN": ("minnesota", 46.3, -94.3),
    "MS": ("mississippi", 32.7, -89.7), "MO": ("missouri", 38.4, -92.5), "MT": ("montana", 47.0, -109.6),
    "NE": ("nebraska", 41.5, -99.8), "NV": ("nevada", 39.3, -116.6), "NH": ("new hampshire", 43.7, -71.6),
    "NJ": ("new jersey", 40.2, -74.7), "NM": ("new mexico", 34.4, -106.1), "NY": ("new york", 42.9, -75.5),
    "NC": ("north carolina", 35.6, -79.4), "ND": ("north dakota", 47.5, -100.5), "OH": ("ohio", 40.3, -82.8),
    "OK": ("oklahoma", 35.6, -97.5), "OR": ("oregon", 44.0, -120.6), "PA": ("pennsylvania", 40.9, -77.8),
    "RI": ("rhode island", 41.7, -71.5), "SC": ("south carolina", 33.9, -80.9), "SD": ("south dakota", 44.4, -100.2),
    "TN": ("tennessee", 35.9, -86.4), "TX": ("texas", 31.0, -99.3), "UT": ("utah", 39.3, -111.7),
    "VT": ("vermont", 44.1, -72.7), "VA": ("virginia", 37.5, -78.9), "WA": ("washington", 47.4, -120.5),
    "WV": ("west virginia", 38.6, -80.6), "WI": ("wisconsin", 44.6, -89.9), "WY": ("wyoming", 43.0, -107.5),
    "ON": ("ontario", 44.0, -79.5), "QC": ("quebec", 46.8, -71.2), "BC": ("british columbia", 49.3, -123.1),
    "AB": ("alberta", 52.0, -114.0), "MB": ("manitoba", 49.9, -97.1), "NS": ("nova scotia", 44.7, -63.6),
}

# Big cities (lowercase name -> latitude, longitude). Team cities are matched too.
CITIES = {
    "atlanta": (33.75, -84.39), "boston": (42.36, -71.06), "brooklyn": (40.68, -73.94),
    "new york": (40.71, -74.01), "new york city": (40.71, -74.01), "nyc": (40.71, -74.01),
    "manhattan": (40.78, -73.97), "bronx": (40.84, -73.87), "queens": (40.73, -73.79),
    "staten island": (40.58, -74.15), "newark": (40.74, -74.17), "jersey city": (40.73, -74.08),
    "charlotte": (35.23, -80.84), "chicago": (41.88, -87.63), "cleveland": (41.50, -81.69),
    "dallas": (32.78, -96.80), "fort worth": (32.76, -97.33), "arlington": (32.74, -97.11),
    "denver": (39.74, -104.99), "colorado springs": (38.83, -104.82), "detroit": (42.33, -83.05),
    "san francisco": (37.77, -122.42), "oakland": (37.80, -122.27), "san jose": (37.34, -121.89),
    "houston": (29.76, -95.37), "austin": (30.27, -97.74), "el paso": (31.76, -106.49),
    "indianapolis": (39.77, -86.16), "los angeles": (34.05, -118.24), "la": (34.05, -118.24),
    "long beach": (33.77, -118.19), "inglewood": (33.96, -118.35), "anaheim": (33.84, -117.91),
    "san diego": (32.72, -117.16), "fresno": (36.74, -119.79), "sacramento": (38.58, -121.49),
    "memphis": (35.15, -90.05), "nashville": (36.16, -86.78), "knoxville": (35.96, -83.92),
    "miami": (25.76, -80.19), "fort lauderdale": (26.12, -80.14), "tampa": (27.95, -82.46),
    "orlando": (28.54, -81.38), "jacksonville": (30.33, -81.66), "tallahassee": (30.44, -84.28),
    "milwaukee": (43.04, -87.91), "madison": (43.07, -89.40), "minneapolis": (44.98, -93.27),
    "st. paul": (44.95, -93.09), "saint paul": (44.95, -93.09), "new orleans": (29.95, -90.07),
    "baton rouge": (30.45, -91.19), "oklahoma city": (35.47, -97.52), "okc": (35.47, -97.52),
    "tulsa": (36.15, -95.99), "philadelphia": (39.95, -75.17), "philly": (39.95, -75.17),
    "pittsburgh": (40.44, -80.00), "phoenix": (33.45, -112.07), "tucson": (32.22, -110.97),
    "portland": (45.52, -122.68), "seattle": (47.61, -122.33), "spokane": (47.66, -117.43),
    "san antonio": (29.42, -98.49), "toronto": (43.65, -79.38), "salt lake city": (40.76, -111.89),
    "washington": (38.91, -77.04), "baltimore": (39.29, -76.61), "richmond": (37.54, -77.44),
    "virginia beach": (36.85, -75.98), "raleigh": (35.78, -78.64), "durham": (35.99, -78.90),
    "columbus": (39.96, -83.00), "cincinnati": (39.10, -84.51), "louisville": (38.25, -85.76),
    "lexington": (38.04, -84.50), "st. louis": (38.63, -90.20), "saint louis": (38.63, -90.20),
    "kansas city": (39.10, -94.58), "omaha": (41.26, -95.93), "las vegas": (36.17, -115.14),
    "albuquerque": (35.08, -106.65), "birmingham": (33.52, -86.80), "buffalo": (42.89, -78.88),
    "rochester": (43.16, -77.61), "hartford": (41.77, -72.67), "providence": (41.82, -71.41),
    "boise": (43.62, -116.20), "honolulu": (21.31, -157.86), "anchorage": (61.22, -149.90),
    "vancouver": (49.28, -123.12), "montreal": (45.50, -73.57), "ottawa": (45.42, -75.70),
    "calgary": (51.05, -114.07), "edmonton": (53.55, -113.49), "winnipeg": (49.90, -97.14),
}


def _miles(a, b):
    (lat1, lon1), (lat2, lon2) = a, b
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 3959 * 2 * math.asin(math.sqrt(h))


def _place(text: str):
    """Coordinates for 'City', 'City, ST', 'City, State' or 'State'. None if unknown."""
    parts = [p.strip().lower() for p in re.split(r",", text) if p.strip()]
    if not parts:
        return None
    if parts[0] in CITIES:
        return CITIES[parts[0]]
    for part in reversed(parts):
        for abbr, (name, lat, lon) in REGIONS.items():
            if part in (abbr.lower(), name):
                return lat, lon
    return None


def local_teams(text: str | None):
    """The nearest NBA team(s) to a hometown, and how far away they are.

    Returns (list of team abbreviations, miles to the nearest), or ([], None)
    if the place isn't recognized. Two teams are returned when they share a
    city (LA, New York).
    """
    where = _place(text or "")
    if where is None:
        return [], None
    dist = {abbr: _miles(where, (lat, lon)) for abbr, (_, lat, lon) in TEAMS.items()}
    nearest = min(dist.values())
    teams = [a for a, d in sorted(dist.items(), key=lambda kv: kv[1]) if d <= nearest + 25]
    return teams, round(nearest)


def describe(text: str | None) -> dict:
    """What the quiz shows under the hometown box."""
    teams, miles = local_teams(text)
    if not text or not text.strip():
        return {"teams": [], "message": ""}
    if not teams:
        return {"teams": [], "message": "We don't know that place yet, so we'll skip the hometown boost."}
    names = " and the ".join(TEAMS[t][0] for t in teams)
    far = f" (about {miles} miles away)" if miles > 60 else ""
    return {"teams": teams, "message": f"Your local team: the {names}{far}."}
