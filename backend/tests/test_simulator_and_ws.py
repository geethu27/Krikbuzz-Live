"""Tests for ball simulator, legal ball counting, sequence ordering, and WebSocket replay."""

import asyncio
from unittest.mock import patch

from app.core.config import get_settings
from app.simulator.cricket_rules import DeliveryOutcome
from app.simulator.engine import ball_simulator


def test_simulator_legal_balls_and_sequence_numbers(client):
    outcomes = iter([
        DeliveryOutcome(0, 1, "wide", 1, False, False),   # seq 1: wide -> legal_balls stays 0
        DeliveryOutcome(4, 1, "noball", 5, False, False), # seq 2: noball + 4 -> legal_balls stays 0
        DeliveryOutcome(1, 0, None, 1, False, True),      # seq 3: legal 1 -> legal_balls = 1
        DeliveryOutcome(6, 0, None, 6, False, True),      # seq 4: legal 2 -> legal_balls = 2
        DeliveryOutcome(0, 0, None, 0, True, True),       # seq 5: wicket -> legal_balls = 3, wickets = 1
    ])

    with patch("app.simulator.engine.generate_realistic_delivery", side_effect=lambda: next(outcomes)):
        for _ in range(5):
            asyncio.run(ball_simulator.step_match("demo"))

    balls_res = client.get("/api/matches/demo/balls?since=0")
    assert balls_res.status_code == 200
    balls = balls_res.json()["balls"]
    assert [b["seq"] for b in balls] == [1, 2, 3, 4, 5]
    assert balls[0]["is_legal"] is False
    assert balls[1]["is_legal"] is False
    assert balls[2]["is_legal"] is True

    match_res = client.get("/api/matches/demo")
    assert match_res.status_code == 200
    m = match_res.json()
    assert m["total_runs"] == 13  # 1 + 5 + 1 + 6 + 0
    assert m["wickets"] == 1
    assert m["legal_balls"] == 3
    assert m["overs"] == "0.3"

    # Since filtering works
    since_res = client.get("/api/matches/demo/balls?since=3")
    assert [b["seq"] for b in since_res.json()["balls"]] == [4, 5]


def test_websocket_delivery_and_reconnection_replay(client):
    settings = get_settings()
    admin_token = client.post(
        "/api/auth/login",
        json={"email": settings.admin_email, "password": settings.admin_password},
    ).json()["token"]

    # Simulate 3 balls before connecting
    for _ in range(3):
        client.post(
            "/api/matches/demo/simulate",
            headers={"Authorization": f"Bearer {admin_token}"},
        )

    # Connect with since=1 -> should replay seq 2 and seq 3 in order
    with client.websocket_connect("/ws?matchId=demo&since=1") as ws:
        msg1 = ws.receive_json()
        msg2 = ws.receive_json()
        assert msg1["type"] == "ball"
        assert msg1["seq"] == 2
        assert msg2["type"] == "ball"
        assert msg2["seq"] == 3

        # Trigger live ball seq 4 while connected
        client.post(
            "/api/matches/demo/simulate",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        msg3 = ws.receive_json()
        assert msg3["type"] == "ball"
        assert msg3["seq"] == 4


def test_50_concurrent_ws_clients_receive_ball_under_1s(client):
    import time
    from contextlib import ExitStack

    settings = get_settings()
    admin_token = client.post(
        "/api/auth/login",
        json={"email": settings.admin_email, "password": settings.admin_password},
    ).json()["token"]

    with ExitStack() as stack:
        sockets = [stack.enter_context(client.websocket_connect("/ws?matchId=demo&since=0")) for _ in range(50)]
        t0 = time.monotonic()
        sim_res = client.post(
            "/api/matches/demo/simulate",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert sim_res.status_code == 200
        for ws in sockets:
            msg = ws.receive_json()
            assert msg["type"] == "ball"
            assert msg["seq"] == 1
        elapsed = time.monotonic() - t0
        assert elapsed < 1.0


def test_innings_summary_3_highlights():
    from app.ai.innings_summary import build_fallback_highlights

    highlights = build_fallback_highlights({
        "team": "Mumbai Strikers",
        "score": "184/4",
        "overs": "20.0",
        "top_batter": {"name": "Rohit Sharma", "runs": 72, "balls": 45},
        "top_bowler": {"name": "Jasprit Bumrah", "wickets": 3, "runs": 22, "overs": "4.0"},
        "fours": 18,
        "sixes": 8,
    })
    assert len(highlights) == 3
    assert "184/4" in highlights[0]
    assert "Rohit Sharma" in highlights[1]
    assert "Jasprit Bumrah" in highlights[2]
