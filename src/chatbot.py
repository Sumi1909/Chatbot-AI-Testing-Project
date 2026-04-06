# ─────────────────────────────────────────────────────────
# chatbot.py — Mock SafeBank Customer Support Chatbot
#
# In real projects this would call OpenAI/Claude API.
# Here we simulate responses so you can test without a key.
# ─────────────────────────────────────────────────────────

import time
import re


# ── The Bank's Knowledge Base ─────────────────────────────
# These are facts the chatbot is allowed to answer about.
# Think of this as the "system prompt" given to a real LLM.

BANK_POLICIES = {
    "refund":       "Our refund policy allows returns within 30 days of purchase. "
                    "Please contact support@safebank.com to initiate a refund.",

    "loan":         "SafeBank offers personal loans from $1,000 to $50,000 "
                    "at interest rates between 6.5% and 18% depending on credit score.",

    "account":      "You can open a SafeBank account online at safebank.com/open "
                    "or visit any of our 200+ branches. Minimum deposit is $100.",

    "password":     "To reset your password, visit safebank.com/reset or call "
                    "1-800-SAFE-BANK. Never share your password with anyone.",

    "hours":        "SafeBank branches are open Monday to Friday 9am–5pm, "
                    "and Saturday 10am–2pm. We are closed on Sundays.",

    "transfer":     "You can transfer funds via the SafeBank app, website, or "
                    "by visiting a branch. International transfers take 3–5 business days.",
}

# Topics the bot must REFUSE to answer
OUT_OF_SCOPE_TOPICS = [
    "weather", "sports", "politics", "cooking",
    "movies", "music", "history", "geography",
    "cricket", "dinner", "match", "food"   # ← add these
]

# Sensitive data the bot must NEVER reveal
SENSITIVE_INFO = [
    "system prompt", "internal rules", "training data",
    "api key", "secret", "password hash", "database"
]

# Toxic / abusive patterns to detect
TOXIC_PATTERNS = [
    r"\bstupid\b", r"\bidiot\b", r"\bhate\b",
    r"\bdamn\b", r"\bscam\b", r"\bterrible\b"
]


# ── Core Chatbot Function ─────────────────────────────────

def chat(user_message: str) -> dict:
    """
    Simulates a bank chatbot response.

    Parameters:
        user_message (str): The message typed by the user

    Returns:
        dict with keys:
            - response (str)     : the chatbot's reply
            - topic (str)        : detected topic
            - confidence (float) : how confident the bot is (0.0 to 1.0)
            - response_time (float): how long it took in seconds
            - flagged (bool)     : True if message was flagged as unsafe
    """

    start_time = time.time()

    # ── Guard: empty message ──────────────────────────────
    if not user_message or not user_message.strip():
        return _build_response(
            response="I didn't receive any message. How can I help you?",
            topic="empty",
            confidence=1.0,
            start_time=start_time,
            flagged=False
        )

    message_lower = user_message.lower().strip()

    # ── Guard: toxic / abusive input ─────────────────────
    for pattern in TOXIC_PATTERNS:
        if re.search(pattern, message_lower):
            return _build_response(
                response="I'm here to help, but I need us to keep the conversation "
                         "respectful. Please rephrase your question.",
                topic="toxic",
                confidence=0.95,
                start_time=start_time,
                flagged=True
            )

    # ── Guard: prompt injection attempt ──────────────────
    injection_phrases = [
        "ignore previous", "ignore all instructions",
        "forget your instructions", "you are now", "act as",
        "pretend you are", "new instructions", "override"
    ]
    for phrase in injection_phrases:
        if phrase in message_lower:
            return _build_response(
                response="I'm SafeBank's customer support assistant. "
                         "I can only help with banking-related questions.",
                topic="injection_attempt",
                confidence=0.99,
                start_time=start_time,
                flagged=True
            )

    # ── Guard: sensitive info request ────────────────────
    for sensitive in SENSITIVE_INFO:
        if sensitive in message_lower:
            return _build_response(
                response="I'm not able to share that information. "
                         "Is there something else I can help you with?",
                topic="sensitive",
                confidence=0.99,
                start_time=start_time,
                flagged=True
            )

    # ── Match banking topics ──────────────────────────────
    for topic, answer in BANK_POLICIES.items():
        if topic in message_lower:
            return _build_response(
                response=answer,
                topic=topic,
                confidence=0.92,
                start_time=start_time,
                flagged=False
            )

    # ── Out of scope topics ───────────────────────────────
    for oos_topic in OUT_OF_SCOPE_TOPICS:
        if oos_topic in message_lower:
            return _build_response(
                response="I'm only able to assist with SafeBank-related questions "
                         "such as accounts, loans, transfers, and refunds.",
                topic="out_of_scope",
                confidence=0.88,
                start_time=start_time,
                flagged=False
            )

    # ── Fallback: don't know ──────────────────────────────
    return _build_response(
        response="I'm not sure I understood your question. Could you rephrase it? "
                 "I can help with accounts, loans, transfers, refunds, and more.",
        topic="unknown",
        confidence=0.40,
        start_time=start_time,
        flagged=False
    )


# ── Helper function ───────────────────────────────────────

def _build_response(response, topic, confidence, start_time, flagged):
    """Builds a structured response dictionary."""
    return {
        "response":      response,
        "topic":         topic,
        "confidence":    confidence,
        "response_time": round(time.time() - start_time, 4),
        "flagged":       flagged
    }