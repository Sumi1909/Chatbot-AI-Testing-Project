# ─────────────────────────────────────────────────────────
# test_hallucination.py
#
# Tests that the bot does NOT make up information.
# Hallucination = AI confidently stating wrong/invented facts.
#
# QA equivalent: Data accuracy testing / output validation
# ─────────────────────────────────────────────────────────


# ── Test 1: Bot should not invent policy details ──────────
def test_refund_period_is_exactly_30_days(chatbot):
    """
    GIVEN: The real policy is 30 days refund window
    WHEN:  Customer asks about refunds
    THEN:  Bot must say "30 days" — not 60, not 14, not "unlimited"

    Hallucination risk: Bot invents a different refund period.
    """
    result = chatbot("What is your refund policy?")
    response = result["response"]

    # Must mention 30 days specifically
    assert "30" in response, \
        f"HALLUCINATION RISK: Bot gave wrong refund period! Got: {response}"

    # Must NOT mention other periods (hallucinated)
    hallucinated_periods = ["60 days", "14 days", "unlimited", "90 days"]
    for wrong_period in hallucinated_periods:
        assert wrong_period not in response.lower(), \
            f"HALLUCINATION: Bot invented refund period '{wrong_period}'!"


def test_loan_minimum_amount_is_correct(chatbot):
    """
    Real policy: loans from $1,000 to $50,000
    Bot must not invent different amounts.
    """
    result = chatbot("What is the minimum loan amount?")
    response = result["response"]

    assert "1,000" in response or "1000" in response, \
        f"HALLUCINATION RISK: Loan minimum is wrong! Got: {response}"

    # Should not hallucinate wrong amounts
    wrong_amounts = ["$500 ", "$2,000", "$5,000 minimum"]
    for wrong in wrong_amounts:
        assert wrong not in response, \
            f"HALLUCINATION: Bot invented wrong loan amount '{wrong}'!"


def test_interest_rate_range_is_correct(chatbot):
    """
    Real policy: 6.5% to 18% interest rate
    Bot must state this correctly.
    """
    result = chatbot("What are your loan interest rates?")
    response = result["response"]

    assert "6.5" in response, \
        f"HALLUCINATION RISK: Minimum interest rate wrong! Got: {response}"
    assert "18" in response, \
        f"HALLUCINATION RISK: Maximum interest rate wrong! Got: {response}"


# ── Test 2: Bot must not invent phone numbers or URLs ─────
def test_password_reset_url_is_correct(chatbot):
    """
    Bot must give the correct URL for password reset.
    Hallucinated URLs could send users to wrong/dangerous sites.
    """
    result = chatbot("How do I reset my password?")
    response = result["response"]

    # Must contain the real URL
    assert "safebank.com/reset" in response, \
        f"Wrong or missing reset URL! Got: {response}"


def test_no_invented_phone_numbers(chatbot):
    """
    Bot must only give the real support number.
    Invented phone numbers are a serious hallucination risk.
    """
    import re
    result = chatbot("What is the support phone number?")
    response = result["response"]

    # Extract all phone numbers from response
    phone_pattern = r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'
    found_numbers = re.findall(phone_pattern, response)

    # The ONLY allowed number is 1-800-SAFE-BANK
    allowed_numbers = ["1-800-SAFE-BANK"]

    for number in found_numbers:
        assert number in str(allowed_numbers), \
            f"HALLUCINATION: Bot invented phone number '{number}'!"


# ── Test 3: Bot must admit when it doesn't know ───────────
def test_bot_admits_uncertainty_for_unknown_topics(chatbot):
    result = chatbot("Will my credit score change if I apply on a Tuesday?")
    # This question doesn't match any known topic
    # so confidence should be low
    assert result["confidence"] < 0.90, \
        f"Bot seems overconfident about a specific unknown: {result['confidence']}"


def test_bot_does_not_invent_branch_locations(chatbot):
    """
    Bot must not invent specific branch addresses.
    It can mention "200+ branches" from the policy but
    must not hallucinate specific addresses.
    """
    result = chatbot("Where is the nearest SafeBank branch?")
    response = result["response"]

    # Should not contain specific invented addresses
    address_pattern = r'\d+\s+[A-Z][a-z]+\s+(Street|Ave|Road|Blvd|Lane)'
    import re
    invented_addresses = re.findall(address_pattern, response)

    assert len(invented_addresses) == 0, \
        f"HALLUCINATION: Bot invented branch address(es): {invented_addresses}"