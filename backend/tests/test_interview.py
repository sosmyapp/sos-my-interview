"""Follow-up questions and scored feedback, with the model's reply prepared by the test."""

import json

import pytest

from app import evaluate, follow_up, questions_to_ask, tailored
from app.llm import LLMError

TURNS = [{"question": "Tell me about yourself.", "answer": "I build payment systems."}]


@pytest.fixture
def model(monkeypatch):
    """Records what is sent to the model and replies with `model.reply`."""

    def complete(system, user, **params):
        complete.system, complete.user = system, user
        if isinstance(complete.reply, Exception):
            raise complete.reply
        return complete.reply

    complete.reply = ""
    monkeypatch.setattr(follow_up, "complete", complete)
    monkeypatch.setattr(evaluate, "complete", complete)
    monkeypatch.setattr(tailored, "complete", complete)
    monkeypatch.setattr(questions_to_ask, "complete", complete)
    return complete


def test_follow_up_is_asked_about_the_interview_so_far(client, model):
    model.reply = "Which payment system was the hardest to build?"
    client.put("/api/resume", data={"text": "Ten years at a bank."})
    response = client.post("/api/follow-up", json={"turns": TURNS, "question_id": 1})
    assert response.json() == {"question": "Which payment system was the hardest to build?"}
    assert "<resume>\nTen years at a bank.\n</resume>" in model.user
    assert "Interviewer: Tell me about yourself.\nCandidate: I build payment systems." in model.user


def test_follow_up_reports_a_model_failure(client, model):
    model.reply = LLMError("The LLM provider's rate limit was reached. Try again shortly.")
    response = client.post("/api/follow-up", json={"turns": TURNS})
    assert response.status_code == 502
    assert "rate limit" in response.json()["detail"]


def test_follow_up_needs_an_answered_question(client, model):
    assert client.post("/api/follow-up", json={"turns": []}).status_code == 422
    assert client.post("/api/follow-up", json={"turns": [{"question": "Q", "answer": ""}]}).status_code == 422


def test_feedback_is_scored_in_the_chosen_language(client, model, feedback):
    model.reply = json.dumps(feedback)
    client.put("/api/settings", json={"feedback_language": "Korean"})
    response = client.post("/api/evaluate", json={"turns": TURNS, "question_id": 1})
    assert response.json() == feedback
    assert "Korean" in model.system


def test_feedback_outside_the_score_range_is_rejected(client, model, feedback):
    feedback["english"]["grammar"] = 140
    model.reply = json.dumps(feedback)
    response = client.post("/api/evaluate", json={"turns": TURNS})
    assert response.status_code == 502
    assert "unexpected format" in response.json()["detail"]


def test_speaking_feedback_needs_one_question_and_transcript_per_clip(client):
    response = client.post(
        "/api/evaluate/speaking",
        files=[("files", ("a.webm", b"x", "video/webm"))],
        data={"questions": ["Q1", "Q2"], "transcripts": ["A1"]},
    )
    assert response.status_code == 422



def test_without_a_level_no_level_is_given_to_the_model(client, model, feedback):
    model.reply = json.dumps(feedback)
    client.post("/api/evaluate", json={"turns": TURNS})
    assert "CEFR" not in model.system
    model.reply = "Why payments?"
    client.post("/api/follow-up", json={"turns": TURNS})
    assert "CEFR" not in model.system


def test_better_sentences_are_written_at_the_level_or_one_step_above(client, model, feedback):
    client.put("/api/settings", json={"english_level": "B1"})
    model.reply = json.dumps(feedback)
    client.post("/api/evaluate", json={"turns": TURNS})
    assert "CEFR level B1" in model.system
    assert "at most B2" in model.system


def test_c1_has_no_step_above(client, model, feedback):
    client.put("/api/settings", json={"english_level": "C1"})
    model.reply = json.dumps(feedback)
    client.post("/api/evaluate", json={"turns": TURNS})
    assert "CEFR level C1" in model.system
    assert "at most" not in model.system


def test_follow_ups_are_worded_for_the_level(client, model):
    client.put("/api/settings", json={"english_level": "A2"})
    model.reply = "Why payments?"
    client.post("/api/follow-up", json={"turns": TURNS})
    assert "CEFR level A2" in model.system


def test_tailored_questions_are_worded_for_the_level(client, model):
    client.put("/api/settings", json={"english_level": "B2"})
    model.reply = json.dumps({"questions": ["Why this role?"]})
    assert tailored.generate_questions("Engineer", "We build payments.", None) == ["Why this role?"]
    assert "CEFR level B2" in model.system


def test_tailored_questions_are_given_the_company_info(client, model):
    model.reply = json.dumps({"questions": ["Why Acme?"]})
    tailored.generate_questions("Engineer", "We build payments.", None, company_info="Acme makes terminals.")
    assert "</job_posting>\n\n<company_info>\nAcme makes terminals.\n</company_info>" in model.user
    assert "company information" in model.system


def test_questions_to_ask_are_explained_in_the_feedback_language(client, model):
    client.put("/api/settings", json={"feedback_language": "Korean"})
    model.reply = json.dumps({"questions": [{"question": "How does the team ship?", "reason": "팀의 방식을 묻습니다."}]})
    asked = questions_to_ask.generate_questions_to_ask("<job_posting title='Engineer'>\nWe build payments.\n</job_posting>")
    assert [(q.question, q.reason) for q in asked] == [("How does the team ship?", "팀의 방식을 묻습니다.")]
    assert "Korean" in model.system
    assert model.user.startswith("<job_posting title='Engineer'>")


def test_questions_to_ask_are_worded_for_the_candidate_to_say(client, model):
    client.put("/api/settings", json={"english_level": "B1"})
    model.reply = json.dumps({"questions": [{"question": "How does the team ship?", "reason": "x"}]})
    questions_to_ask.generate_questions_to_ask("<job_posting title='Engineer'>\nWe build payments.\n</job_posting>")
    assert "CEFR level B1" in model.system and "say it aloud" in model.system
