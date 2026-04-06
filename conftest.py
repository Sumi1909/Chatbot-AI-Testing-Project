# ─────────────────────────────────────────────────────────
# conftest.py — Shared fixtures for all test files
#
# Fixtures are reusable setup functions.
# Any test file can use these without importing them.
# ─────────────────────────────────────────────────────────

import pytest
import sys
import os

# Makes Python find src/chatbot.py from any test file
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from src.chatbot import chat


@pytest.fixture
def chatbot():
    """
    Returns the chat function ready to use.
    Every test that needs the chatbot gets this automatically.

    Usage in test file:
        def test_something(chatbot):
            result = chatbot("hello")
    """
    return chat


@pytest.fixture
def valid_response(chatbot):
    """
    Returns a pre-made valid response to reuse in multiple tests.
    Avoids calling the chatbot repeatedly for the same thing.
    """
    return chatbot("How do I get a refund?")


@pytest.fixture
def banking_topics():
    """
    Returns list of valid banking topics the bot should handle.
    Use this in parametrized tests.
    """
    return [
        "refund", "loan", "account",
        "password", "hours", "transfer"
    ]