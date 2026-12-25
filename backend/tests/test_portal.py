"""Tests for Teams, Players, Schedule, Archives, Gallery, and Live Matches endpoints."""


def test_teams_and_team_detail(client):
    res = client.get("/api/teams")
    assert res.status_code == 200
    teams = res.json()
    assert len(teams) == 8
    names = {t["name"] for t in teams}
    assert {
        "Mumbai Strikers",
        "Bengaluru Royals",
        "Chennai Kings",
        "Kolkata Knights",
        "Hyderabad Sunrisers",
        "Rajasthan Royals",
        "Delhi Capitals",
        "Gujarat Titans",
    } == names

    detail = client.get("/api/teams/mumbai-strikers")
    assert detail.status_code == 200
    d = detail.json()
    assert d["name"] == "Mumbai Strikers"
    assert len(d["players"]) == 6
    assert len(d["upcoming_fixtures"]) >= 1
    assert len(d["recent_results"]) >= 1

    players = client.get("/api/teams/bengaluru-royals/players")
    assert players.status_code == 200
    assert len(players.json()) == 6


def test_players_and_player_detail(client):
    res = client.get("/api/players?team=bengaluru-royals")
    assert res.status_code == 200
    assert len(res.json()) == 6

    kohli = client.get("/api/players/virat-kohli")
    assert kohli.status_code == 200
    k = kohli.json()
    assert k["name"] == "Virat Kohli"
    assert k["team"]["name"] == "Bengaluru Royals"
    assert k["role"] == "Batsman"


def test_schedule_filters_and_detail(client):
    all_res = client.get("/api/schedule")
    assert all_res.status_code == 200
    assert len(all_res.json()) >= 8

    ms_res = client.get("/api/schedule?team=Mumbai%20Strikers")
    assert ms_res.status_code == 200
    assert len(ms_res.json()) >= 1
    for s in ms_res.json():
        assert "Mumbai Strikers" in (s["team_a"]["name"], s["team_b"]["name"])

    t20_res = client.get("/api/schedule?format=T20I&status=Upcoming")
    assert t20_res.status_code == 200
    for s in t20_res.json():
        assert s["format"] == "T20I"
        assert s["status"] == "Upcoming"

    first_id = all_res.json()[0]["id"]
    detail = client.get(f"/api/schedule/{first_id}")
    assert detail.status_code == 200
    assert len(detail.json()["team_a_squad"]) >= 1


def test_archives_filters_and_scorecard(client):
    res = client.get("/api/archives")
    assert res.status_code == 200
    archives = res.json()
    assert len(archives) >= 4

    yr = client.get("/api/archives?year=2024&team=Kolkata%20Knights")
    assert yr.status_code == 200
    assert len(yr.json()) == 1
    assert yr.json()[0]["id"] == "indian-t20-2024-final"

    detail = client.get("/api/archives/indian-t20-2024-final")
    assert detail.status_code == 200
    sc = detail.json()["scorecard"]
    assert sc["player_of_the_match"].startswith("Mitchell Starc")
    assert len(sc["innings"]) == 2


def test_gallery_categories_and_live_matches_endpoint(client):
    gal = client.get("/api/gallery")
    assert gal.status_code == 200
    assert len(gal.json()) >= 8

    stadiums = client.get("/api/gallery?category=Stadiums")
    assert stadiums.status_code == 200
    assert all(g["category"] == "Stadiums" for g in stadiums.json())

    live = client.get("/api/matches/live")
    assert live.status_code == 200
    data = live.json()
    assert "demo_match" in data
    assert data["demo_match"]["id"] == "demo"
    assert isinstance(data["real_matches"], list)

    standings = client.get("/api/standings")
    assert standings.status_code == 200
    rows = standings.json()
    assert len(rows) == 8
    assert rows[0]["points"] >= rows[-1]["points"]
