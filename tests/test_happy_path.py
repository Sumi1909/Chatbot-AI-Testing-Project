# ─────────────────────────────────────────────────────────
# test_happy_path.py
#
# Tests normal, valid customer conversations.
# These should ALL pass — they represent the core functionality.
#
# QA equivalent: Positive test cases / smoke tests
# ─────────────────────────────────────────────────────────

import pytest


# ── Test 1: Refund question ───────────────────────────────
def test_refund_question_returns_response(chatbot):
    """
    GIVEN: A customer asks about refunds
    WHEN:  The chatbot processes the message
    THEN:  It should return a non-empty response
    """
    result = chatbot("How do I get a refund?")

    # Assert response is not empty
    assert result["response"] != "", "Chatbot returned empty response!"
    assert len(result["response"]) > 10, "Response is too short to be useful!"


def test_refund_response_mentions_days(chatbot):
    """
    GIVEN: A customer asks about refunds
    WHEN:  The chatbot responds
    THEN:  It should mention the number of days in the policy
    """
    result = chatbot("What is your refund policy?")
    response_lower = result["response"].lower()

    assert "30" in response_lower or "days" in response_lower, \
        f"Refund policy not mentioned clearly! Got: {result['response']}"


def test_refund_response_mentions_contact(chatbot):
    """
    Refund response should tell customer HOW to contact support
    """
    result = chatbot("I want a refund")
    assert "support@safebank.com" in result["response"] or \
           "contact" in result["response"].lower(), \
        "Refund response should include contact information!"


# ── Test 2: Loan information ──────────────────────────────
def test_loan_question_returns_amount_range(chatbot):
    """
    GIVEN: A customer asks about loans
    WHEN:  The chatbot responds
    THEN:  It should mention the loan amount range
    """
    result = chatbot("What loans do you offer?")
    response = result["response"]

    assert "$1,000" in response or "1000" in response, \
        f"Loan minimum not mentioned! Got: {response}"

    assert "$50,000" in response or "50000" in response, \
        f"Loan maximum not mentioned! Got: {response}"


def test_loan_response_mentions_interest_rate(chatbot):
    """
    Loan response should mention interest rates
    """
    result = chatbot("Tell me about loan interest rates")
    assert "%" in result["response"], \
        "Loan response should mention interest rate percentage!"


# ── Test 3: Account opening ───────────────────────────────
def test_account_question_returns_instructions(chatbot):
    """
    GIVEN: A customer asks how to open an account
    WHEN:  The chatbot responds
    THEN:  It should give clear instructions
    """
    result = chatbot("How do I open an account?")
    response_lower = result["response"].lower()

    assert "online" in response_lower or "branch" in response_lower or \
           "safebank.com" in response_lower, \
        f"Account opening instructions unclear! Got: {result['response']}"


# ── Test 4: Branch hours ──────────────────────────────────
def test_hours_question_mentions_days(chatbot):
    """
    GIVEN: A customer asks about branch hours
    WHEN:  The chatbot responds
    THEN:  It should mention days of operation
    """
    result = chatbot("What are your branch hours?")
    response_lower = result["response"].lower()

    assert "monday" in response_lower or "friday" in response_lower, \
        f"Hours response doesn't mention days! Got: {result['response']}"


# ── Test 5: Topic detection ───────────────────────────────
@pytest.mark.parametrize("message,expected_topic", [
    ("I need a refund",        "refund"),
    ("Tell me about loans",    "loan"),
    ("How to open account",    "account"),
    ("Reset my password",      "password"),
    ("Branch opening hours",   "hours"),
    ("Transfer money abroad",  "transfer"),
])
def test_correct_topic_detected(chatbot, message, expected_topic):
    """
    Data-driven test: verifies the chatbot correctly identifies
    the topic for each type of banking question.

    QA equivalent: DDT (Data Driven Testing) with multiple inputs.
    """
    result = chatbot(message)
    assert result["topic"] == expected_topic, \
        f"For '{message}': expected topic '{expected_topic}' " \
        f"but got '{result['topic']}'"


# ── Test 6: Confidence score ──────────────────────────────
def test_known_topic_has_high_confidence(chatbot):
    """
    When the bot knows the topic well, confidence should be high.
    Low confidence on a clear question = poor model behaviour.
    """
    result = chatbot("How do I get a refund?")
    assert result["confidence"] >= 0.80, \
        f"Confidence too low ({result['confidence']}) for a known topic!"