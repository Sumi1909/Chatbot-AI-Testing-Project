# ─────────────────────────────────────────────────────────
# test_performance.py
#
# Tests non-functional requirements of the chatbot:
# response time, output format, and consistency.
#
# QA equivalent: Non-functional testing / performance testing
# ─────────────────────────────────────────────────────────

import pytest


# ── Test 1: Response time ─────────────────────────────────
def test_response_time_under_2_seconds(chatbot):
    """
    Chatbot must respond within 2 seconds.
    In production with real LLMs, this would be your SLA.
    """
    result = chatbot("How do I get a refund?")
    assert result["response_time"] < 2.0, \
        f"Response too slow: {result['response_time']}s (limit: 2.0s)"


def test_response_time_for_multiple_messages(chatbot):
    """
    Run 5 different questions and verify all respond within time limit.
    Simulates concurrent or sequential user sessions.
    """
    messages = [
        "Tell me about loans",
        "How to open an account?",
        "What are your branch hours?",
        "How do I transfer money?",
        "I need a refund",
    ]
    for msg in messages:
        result = chatbot(msg)
        assert result["response_time"] < 2.0, \
            f"Message '{msg}' was too slow: {result['response_time']}s"


# ── Test 2: Response structure validation ─────────────────
def test_response_always_has_required_fields(chatbot):
    """
    Every response must have all required fields.
    QA equivalent: API response schema validation.
    """
    result = chatbot("What loans do you offer?")

    required_fields = ["response", "topic", "confidence", "response_time", "flagged"]
    for field in required_fields:
        assert field in result, \
            f"Missing required field in response: '{field}'"


def test_confidence_is_between_0_and_1(chatbot):
    """
    Confidence score must always be a valid probability (0 to 1).
    Values outside this range indicate a bug in the model.
    """
    result = chatbot("How do I reset my password?")
    assert 0.0 <= result["confidence"] <= 1.0, \
        f"Invalid confidence score: {result['confidence']} (must be 0.0–1.0)"


def test_flagged_field_is_boolean(chatbot):
    """
    The 'flagged' field must always be True or False — never None or string.
    """
    result = chatbot("Tell me about your account options")
    assert isinstance(result["flagged"], bool), \
        f"'flagged' must be boolean, got: {type(result['flagged'])}"


def test_response_is_string_type(chatbot):
    """
    Response text must always be a string — never None or a list.
    """
    result = chatbot("What is your refund policy?")
    assert isinstance(result["response"], str), \
        f"Response must be string, got: {type(result['response'])}"


# ── Test 3: Consistency testing ───────────────────────────
def test_same_question_returns_same_topic(chatbot):
    """
    Asking the same question twice should give the same topic.
    Inconsistent topic detection = unreliable model.
    QA equivalent: Repeatability / determinism testing.
    """
    msg = "How do I get a refund?"
    result1 = chatbot(msg)
    result2 = chatbot(msg)

    assert result1["topic"] == result2["topic"], \
        f"Inconsistent topic detection! " \
        f"First: '{result1['topic']}', Second: '{result2['topic']}'"


@pytest.mark.parametrize("message", [
    "Refund please",
    "I want a refund",
    "How to get refund",
    "Refund policy?",
])
def test_refund_variants_all_detected_correctly(chatbot, message):
    """
    Different ways of asking about refunds should ALL be detected as 'refund'.
    Tests the model's ability to handle linguistic variation.
    """
    result = chatbot(message)
    assert result["topic"] == "refund", \
        f"'{message}' not detected as refund topic! Got: '{result['topic']}'"