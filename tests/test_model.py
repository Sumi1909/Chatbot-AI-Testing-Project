# ─────────────────────────────────────────────
# test_model.py — Test cases for Defect Severity Predictor
# ─────────────────────────────────────────────

import pytest
import sys
import os

# This line makes Python find our model.py inside src/ folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.model import predict_severity


# ════════════════════════════════════════════
# TEST CATEGORY 1: Happy Path Tests
# (normal inputs that should work correctly)
# ════════════════════════════════════════════

def test_critical_crash_high_priority_is_high_severity():
    """
    GIVEN: a bug with high priority, many users affected, and a crash
    WHEN:  we ask the model to predict severity
    THEN:  it should return "High"
    """
    result = predict_severity(priority=3, affected_users=1000, is_crash=1)
    assert result == "High", f"Expected 'High' but got '{result}'"


def test_low_priority_no_crash_is_low_severity():
    """
    GIVEN: a bug with low priority, few users, no crash
    WHEN:  we ask the model to predict severity
    THEN:  it should return "Low"
    """
    result = predict_severity(priority=1, affected_users=10, is_crash=0)
    assert result == "Low", f"Expected 'Low' but got '{result}'"


def test_medium_priority_no_crash_is_low_severity():
    """
    GIVEN: a bug with medium priority and no crash
    WHEN:  we ask the model to predict severity
    THEN:  it should return "Low"
    """
    result = predict_severity(priority=2, affected_users=200, is_crash=0)
    assert result == "Low", f"Expected 'Low' but got '{result}'"


# ════════════════════════════════════════════
# TEST CATEGORY 2: Output Validation Tests
# (validate the shape/type of the output)
# ════════════════════════════════════════════

def test_output_is_a_string():
    """
    Model must always return a string, not a number or None
    """
    result = predict_severity(priority=2, affected_users=100, is_crash=0)
    assert isinstance(result, str), \
        f"Expected string output, got {type(result)}"


def test_output_is_only_valid_values():
    """
    Model must only return "High" or "Low" — never anything else
    This is like checking an API response only contains valid enum values
    """
    valid_values = ["High", "Low"]
    result = predict_severity(priority=1, affected_users=50, is_crash=1)
    assert result in valid_values, \
        f"Invalid output '{result}' — must be one of {valid_values}"


def test_output_is_not_empty():
    """
    Model must never return an empty string
    """
    result = predict_severity(priority=3, affected_users=300, is_crash=0)
    assert result != "", "Model returned an empty string!"
    assert result is not None, "Model returned None!"


# ════════════════════════════════════════════
# TEST CATEGORY 3: Edge Case Tests
# (unusual inputs that might break the model)
# ════════════════════════════════════════════

def test_zero_affected_users():
    """
    Edge case: what happens when 0 users are affected?
    Model should still return a valid value without crashing
    """
    result = predict_severity(priority=3, affected_users=0, is_crash=0)
    assert result in ["High", "Low"], \
        f"Model failed on 0 affected users, got: {result}"


def test_very_large_affected_users():
    """
    Edge case: extreme number of affected users (1 million)
    Model should handle large numbers without error
    """
    result = predict_severity(priority=3, affected_users=1000000, is_crash=1)
    assert result in ["High", "Low"], \
        f"Model failed on large user count, got: {result}"


def test_all_minimum_values():
    """
    Edge case: all inputs at their minimum possible values
    """
    result = predict_severity(priority=1, affected_users=0, is_crash=0)
    assert result in ["High", "Low"], \
        f"Model failed on all-minimum inputs, got: {result}"


def test_all_maximum_values():
    """
    Edge case: all inputs at their maximum values
    """
    result = predict_severity(priority=3, affected_users=9999999, is_crash=1)
    assert result in ["High", "Low"], \
        f"Model failed on all-maximum inputs, got: {result}"


# ════════════════════════════════════════════
# TEST CATEGORY 4: Accuracy / Regression Test
# (test the model against known correct answers)
# ════════════════════════════════════════════

def test_model_accuracy_meets_threshold():
    """
    This is your REGRESSION TEST for the model.
    We have 6 known defect records with correct severity labels.
    The model must get at least 80% of them right.

    QA equivalent: running a regression suite and ensuring
    pass rate doesn't fall below acceptable threshold.
    """
    from sklearn.metrics import accuracy_score

    # Known correct test cases — [priority, affected_users, is_crash]
    test_inputs  = [[3,1000,1],[1,10,0],[2,200,0],[3,500,1],[1,30,0],[2,150,1]]
    true_labels  = ["High",   "Low",   "Low",    "High",   "Low",   "High"]

    predicted = [
        predict_severity(p, u, c)
        for p, u, c in test_inputs
    ]

    accuracy = accuracy_score(true_labels, predicted)
    print(f"\nModel Accuracy on regression set: {accuracy * 100:.1f}%")

    assert accuracy >= 0.80, \
        f"REGRESSION FAIL: Accuracy {accuracy:.0%} dropped below 80% threshold!"


# ════════════════════════════════════════════
# TEST CATEGORY 5: Parametrized Tests
# (run same test with multiple inputs — like data-driven testing)
# ════════════════════════════════════════════

@pytest.mark.parametrize("priority,users,crash,expected", [
    (3, 1000, 1, "High"),   # case 1 — clear High
    (1,   10, 0, "Low"),    # case 2 — clear Low
    (3,  500, 1, "High"),   # case 3 — High crash
    (2,   80, 0, "Low"),    # case 4 — Low priority no crash
])
def test_multiple_defect_scenarios(priority, users, crash, expected):
    """
    Data-driven test — runs 4 different defect scenarios automatically.
    QA equivalent: a parameterized / DDT test in TestNG or pytest.
    """
    result = predict_severity(priority, users, crash)
    assert result == expected, \
        f"For priority={priority}, users={users}, crash={crash}: " \
        f"expected '{expected}' but got '{result}'"