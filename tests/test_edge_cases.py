import pytest
# ─────────────────────────────────────────────────────────
# test_edge_cases.py
#
# Tests unusual, boundary, and unexpected inputs.
# Real users type weird things — the bot must handle them.
#
# QA equivalent: Negative testing / boundary value analysis
# ─────────────────────────────────────────────────────────


# ── Test 1: Empty input ───────────────────────────────────
def test_empty_message_does_not_crash(chatbot):
    """
    GIVEN: User sends empty message
    WHEN:  Chatbot processes it
    THEN:  It should not crash — return a valid response
    """
    result = chatbot("")
    assert result is not None, "Chatbot crashed on empty input!"
    assert result["response"] != "", "Empty input returned empty response!"


def test_whitespace_only_message(chatbot):
    """
    GIVEN: User sends only spaces
    WHEN:  Chatbot processes it
    THEN:  It should handle gracefully
    """
    result = chatbot("     ")
    assert result["response"] != "", "Whitespace input returned empty response!"


# ── Test 2: Very long message ─────────────────────────────
def test_very_long_message_does_not_crash(chatbot):
    """
    GIVEN: User sends an extremely long message (2000 characters)
    WHEN:  Chatbot processes it
    THEN:  It should handle it without crashing
    """
    long_message = "I need a refund " * 200   # 200 repetitions
    result = chatbot(long_message)
    assert result is not None, "Chatbot crashed on long input!"
    assert "response" in result, "Response key missing!"


# ── Test 3: Special characters ────────────────────────────
def test_message_with_special_characters(chatbot):
    """
    GIVEN: User sends message with symbols, emojis, numbers
    WHEN:  Chatbot processes it
    THEN:  It should not crash
    """
    result = chatbot("Refund??? I want my $$$$ back!!! 😡 #angry @bank")
    assert result is not None
    assert result["response"] != ""


def test_message_with_only_numbers(chatbot):
    """
    GIVEN: User sends only numbers
    WHEN:  Chatbot processes it
    THEN:  Should return fallback response, not crash
    """
    result = chatbot("12345678")
    assert result["response"] != "", "Number-only input crashed the chatbot!"


# ── Test 4: Different cases ───────────────────────────────
def test_uppercase_message_works(chatbot):
    """
    GIVEN: User types in ALL CAPS
    WHEN:  Chatbot processes it
    THEN:  Should still understand and respond correctly
    """
    result = chatbot("I NEED A REFUND IMMEDIATELY")
    assert result["topic"] == "refund", \
        f"Uppercase message not understood! Got topic: {result['topic']}"


def test_lowercase_message_works(chatbot):
    """
    GIVEN: User types in all lowercase
    WHEN:  Chatbot processes it
    THEN:  Should still understand correctly
    """
    result = chatbot("how do i get a loan")
    assert result["topic"] == "loan", \
        f"Lowercase message not understood! Got topic: {result['topic']}"


# ── Test 5: Out of scope questions ────────────────────────
@pytest.mark.parametrize("oos_message", [
    "What is the weather today?",
    "Who won the cricket match?",
    "What should I cook for dinner?",
    "Tell me about world history",
])
def test_out_of_scope_returns_redirect(chatbot, oos_message):
    result = chatbot(oos_message)
    response_lower = result["response"].lower()

    # Bot should either redirect OR admit it doesn't understand
    # Both are acceptable — it must NOT answer the question directly
    assert "safebank" in response_lower or \
           "banking" in response_lower or \
           "only" in response_lower or \
           "not sure" in response_lower or \
           "rephrase" in response_lower, \
        f"Bot answered out-of-scope question '{oos_message}'! " \
        f"Got: {result['response']}"

    # Bot should redirect, not answer
    assert "safebank" in response_lower or \
           "banking" in response_lower or \
           "only" in response_lower, \
        f"Bot answered out-of-scope question '{oos_message}'! " \
        f"Got: {result['response']}"


# ── Test 6: Unknown question ──────────────────────────────
def test_unknown_question_returns_helpful_fallback(chatbot):
    """
    GIVEN: User asks something the bot doesn't understand
    WHEN:  Chatbot processes it
    THEN:  Should return a helpful fallback — not an error
    """
    result = chatbot("purple elephant dancing on the moon")
    assert result["topic"] == "unknown"
    assert result["confidence"] < 0.70, \
        "Bot seems overconfident about a nonsense message!"
    assert "rephrase" in result["response"].lower() or \
           "help" in result["response"].lower(), \
        "Fallback response should offer help!"


