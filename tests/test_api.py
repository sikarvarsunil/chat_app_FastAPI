import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_session_success():
    resp = client.post("/sessions", json={"session_user": "  ABC  "})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data["session_id"], int)
    assert data["session_user"] == "abc"
    assert "created_at" in data


def test_create_session_empty_username():
    resp = client.post("/sessions", json={"session_user": "   "})
    assert resp.status_code == 400


def test_add_message_and_get_messages():
    # create session
    create = client.post("/sessions", json={"session_user": "user1"}).json()
    sid = create["session_id"]

    # add user message
    m1 = client.post(f"/sessions/{sid}/messages", json={"role": "user", "content": "Hello"})
    assert m1.status_code == 200

    # add assistant message
    m2 = client.post(f"/sessions/{sid}/messages", json={"role": "assistant", "content": "Hi there!"})
    assert m2.status_code == 200

    # get all
    got = client.get(f"/sessions/{sid}/messages")
    assert got.status_code == 200
    messages = got.json()
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"

    # filter by role
    only_user = client.get(f"/sessions/{sid}/messages", params={"role": "user"})
    assert only_user.status_code == 200
    assert len(only_user.json()) == 1
    assert only_user.json()[0]["role"] == "user"


def test_add_message_invalid_session():
    resp = client.post("/sessions/999/messages", json={"role": "user", "content": "Hi"})
    assert resp.status_code == 404


def test_add_message_invalid_role():
    create = client.post("/sessions", json={"session_user": "user2"}).json()
    sid = create["session_id"]
    resp = client.post(f"/sessions/{sid}/messages", json={"role": "system", "content": "x"})
    assert resp.status_code == 400
