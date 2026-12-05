from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def test_meta_and_home():
    meta = client.get("/api/meta").json()
    assert meta["players"] and meta["archetypes"]["Bigs"]
    home = client.get("/api/home").json()
    assert home["spotlight"]["name"]


def test_quiz_returns_ten():
    r = client.post("/api/quiz", json={"excites": ["Deep threes and big shots"],
                                       "your_game": "Shooter - I live behind the arc"}).json()
    assert len(r["results"]) == 10 and r["results"][0]["highlights"].startswith("https://")


def test_archetype_similar_player_starter():
    assert client.get("/api/archetype", params={"group": "Bigs", "name": "Rim protector"}).json()["results"]
    sim = client.get("/api/similar", params={"name": "Rudy Gobert"}).json()
    assert sim["results"] and sim["profile"]
    p = client.get("/api/player", params={"name": "Nikola Jokic"}).json()
    assert p["archetype"] and len(p["traits"]) == 10
    assert client.get("/api/player", params={"name": "Nobody"}).status_code == 404
    assert len(client.get("/api/starter").json()["results"]) == 10
