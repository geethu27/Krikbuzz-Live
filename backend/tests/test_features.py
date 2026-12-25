"""Tests for predictions, locking, scoring, leaderboard, chat moderation, rate limiting, and AI Q&A."""

import asyncio
from unittest.mock import patch

from app.services.prediction_service import calculate_prediction_points
from app.simulator.cricket_rules import DeliveryOutcome
from app.simulator.engine import ball_simulator


def _signup_fan(client, email: str, name: str) -> str:
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "password": "securepassword", "name": name},
    )
    return res.json()["token"]


def test_prediction_scoring_rules():
    assert calculate_prediction_points("0-5", 4) == 10
    assert calculate_prediction_points("6-10", 4) == 3
    assert calculate_prediction_points("11+", 4) == 0
    assert calculate_prediction_points("6-10", 8) == 10
    assert calculate_prediction_points("0-5", 8) == 3
    assert calculate_prediction_points("11+", 8) == 3
    assert calculate_prediction_points("11+", 15) == 10


def test_prediction_duplicate_locking_and_leaderboard(client):
    token1 = _signup_fan(client, "p1@example.com", "Predictor One")
    token2 = _signup_fan(client, "p2@example.com", "Predictor Two")

    # Submit valid prediction before over 1 starts
    res1 = client.post(
        "/api/matches/demo/predictions",
        json={"innings": 1, "over": 1, "bucket": "6-10"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert res1.status_code == 201

    # Duplicate prediction rejected
    dup = client.post(
        "/api/matches/demo/predictions",
        json={"innings": 1, "over": 1, "bucket": "0-5"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert dup.status_code == 409

    # Predictor 2 picks 11+
    res2 = client.post(
        "/api/matches/demo/predictions",
        json={"innings": 1, "over": 1, "bucket": "11+"},
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert res2.status_code == 201

    # Simulate 1 ball -> over 1 is now locked, then complete over 1 (total 8 runs -> bucket 6-10)
    over_outcomes = iter([
        DeliveryOutcome(1, 0, None, 1, False, True),
        DeliveryOutcome(2, 0, None, 2, False, True),
        DeliveryOutcome(1, 0, None, 1, False, True),
        DeliveryOutcome(4, 0, None, 4, False, True),
        DeliveryOutcome(0, 0, None, 0, False, True),
        DeliveryOutcome(0, 0, None, 0, False, True),
    ])
    with patch("app.simulator.engine.generate_realistic_delivery", side_effect=lambda: next(over_outcomes)):
        asyncio.run(ball_simulator.step_match("demo"))

        # Over 1 has started -> new prediction for over 1 must be locked (400)
        locked_res = client.post(
            "/api/matches/demo/predictions",
            json={"innings": 1, "over": 1, "bucket": "6-10"},
            headers={"Authorization": f"Bearer {token1}"},
        )
        assert locked_res.status_code == 400

        for _ in range(5):
            asyncio.run(ball_simulator.step_match("demo"))

    # Leaderboard should now reflect 10 pts for Predictor One and 3 pts for Predictor Two
    lb = client.get("/api/matches/demo/leaderboard")
    assert lb.status_code == 200
    entries = lb.json()["leaderboard"]
    assert len(entries) == 2
    assert entries[0]["name"] == "Predictor One"
    assert entries[0]["total_points"] == 10
    assert entries[0]["rank"] == 1
    assert entries[1]["name"] == "Predictor Two"
    assert entries[1]["total_points"] == 3


def test_chat_rate_limiting_and_ai_moderation(client):
    token = _signup_fan(client, "chatter@example.com", "Chatter")

    # Abusive message rejected with 422 and not stored
    bad = client.post(
        "/api/matches/demo/chat",
        json={"text": "You are an idiot!"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert bad.status_code == 422

    # Rate limiter counts all attempts independently of moderation (1st attempt was rejected above)
    for i in range(4):
        ok = client.post(
            "/api/matches/demo/chat",
            json={"text": f"Great shot #{i}!"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert ok.status_code == 201

    rate_limited = client.post(
        "/api/matches/demo/chat",
        json={"text": "One too many!"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert rate_limited.status_code == 429

    # History contains only the 4 accepted messages
    hist = client.get("/api/matches/demo/chat")
    assert len(hist.json()["messages"]) == 4


def test_ask_the_match_grounding(client):
    outcomes = iter([
        DeliveryOutcome(4, 0, None, 4, False, True),
        DeliveryOutcome(6, 0, None, 6, False, True),
    ])
    with patch("app.simulator.engine.generate_realistic_delivery", side_effect=lambda: next(outcomes)):
        asyncio.run(ball_simulator.step_match("demo"))
        asyncio.run(ball_simulator.step_match("demo"))

    res = client.post(
        "/api/matches/demo/ask",
        json={"question": "What is the current run rate?"},
    )
    assert res.status_code == 200
    assert "30.0" in res.json()["answer"]

    unknown = client.post(
        "/api/matches/demo/ask",
        json={"question": "Who won the 1999 World Cup?"},
    )
    assert unknown.status_code == 200
    assert "unavailable" in unknown.json()["answer"].lower()
