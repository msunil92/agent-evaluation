"""Tests for the chat API. The LLM is stubbed, so no Groq calls are made."""
import pytest
from fastapi.testclient import TestClient
from langchain.messages import AIMessage

import app.server as server
from agent.schemas import Answer


@pytest.fixture
def client():
    return TestClient(server.app)


def test_start_session_returns_greeting(client):
    res = client.post("/api/session")

    assert res.status_code == 200
    body = res.json()
    assert body["reply"] == server.GREETING == "How can I help you today?"
    assert body["conversation"] is True
    assert body["session_id"]


def test_start_session_records_greeting_in_agent_history(client):
    session_id = client.post("/api/session").json()["session_id"]

    config = {"configurable": {"thread_id": session_id}}
    messages = server.graph.get_state(config).values["messages"]

    assert len(messages) == 1
    assert isinstance(messages[0], AIMessage)
    assert messages[0].content == server.GREETING


def test_start_session_creates_unique_sessions(client):
    first = client.post("/api/session").json()["session_id"]
    second = client.post("/api/session").json()["session_id"]

    assert first != second


def test_chat_uses_session_from_start(client, monkeypatch):
    seen = {}

    def fake_ask(question, config):
        seen["thread_id"] = config["configurable"]["thread_id"]
        seen["text"] = question.content
        return Answer(answer="Sure, what is your username?", conversation=True)

    monkeypatch.setattr(server, "ask_agent", fake_ask)
    session_id = client.post("/api/session").json()["session_id"]

    res = client.post("/api/chat", json={"message": "I want a refund", "session_id": session_id})

    assert res.status_code == 200
    assert res.json() == {
        "session_id": session_id,
        "reply": "Sure, what is your username?",
        "conversation": True,
    }
    assert seen == {"thread_id": session_id, "text": "I want a refund"}


def test_chat_rejects_blank_message(client):
    res = client.post("/api/chat", json={"message": "   "})

    assert res.status_code == 422


def test_chat_reports_agent_errors(client, monkeypatch):
    def failing_ask(question, config):
        raise RuntimeError("provider down")

    monkeypatch.setattr(server, "ask_agent", failing_ask)

    res = client.post("/api/chat", json={"message": "hello"})

    assert res.status_code == 502
    assert "provider down" in res.json()["detail"]


def test_index_serves_chat_page(client):
    res = client.get("/")

    assert res.status_code == 200
    assert "Refund Support" in res.text
