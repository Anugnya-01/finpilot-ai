"""
utils.py
Shared utility functions: input validation, formatting, and small helpers
used across the Financial Goal Planner app.
"""

import re
from datetime import datetime


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def format_currency(amount: float) -> str:
    """Format a number as Indian Rupees with comma separators (e.g. 12,34,567)."""
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return "₹0"

    is_negative = amount < 0
    amount = abs(amount)
    int_part = int(amount)
    decimal_part = round(amount - int_part, 2)

    s = str(int_part)
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        rest = re.sub(r"(\d)(?=(\d{2})+(?!\d))", r"\1,", rest)
        formatted = rest + "," + last3
    else:
        formatted = s

    if decimal_part > 0:
        formatted += f".{int(round(decimal_part * 100)):02d}"

    return f"{'-' if is_negative else ''}₹{formatted}"


def format_percent(value: float, decimals: int = 1) -> str:
    """Format a numeric value as a percentage string."""
    try:
        return f"{float(value):.{decimals}f}%"
    except (TypeError, ValueError):
        return "0%"


def format_date(date_str: str) -> str:
    """Convert an ISO date string into a human-readable date."""
    if not date_str:
        return "N/A"
    try:
        # Handle both full timestamps and date-only strings, with/without timezone
        cleaned = date_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        return dt.strftime("%d %b %Y")
    except Exception:
        return date_str


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def is_valid_email(email: str) -> bool:
    if not email:
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def is_valid_password(password: str) -> tuple[bool, str]:
    """Return (is_valid, message). Requires at least 6 characters."""
    if not password:
        return False, "Password cannot be empty."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""


def validate_positive_number(value, field_name: str) -> tuple[bool, str]:
    """Validate that a value is a positive number (>= 0)."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return False, f"{field_name} must be a valid number."
    if num < 0:
        return False, f"{field_name} cannot be negative."
    return True, ""


def validate_percentage(value, field_name: str, max_value: float = 100) -> tuple[bool, str]:
    """Validate that a value is a sensible percentage between 0 and max_value."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return False, f"{field_name} must be a valid number."
    if num < 0:
        return False, f"{field_name} cannot be negative."
    if num > max_value:
        return False, f"{field_name} seems unrealistically high (> {max_value}%)."
    return True, ""


def validate_goal_form(data: dict) -> list[str]:
    """
    Validate the full goal input form.
    Returns a list of error messages (empty list = valid).
    """
    errors = []

    if not data.get("goal_name") or not str(data.get("goal_name")).strip():
        errors.append("Goal name is required.")

    ok, msg = validate_positive_number(data.get("goal_amount"), "Goal amount")
    if not ok:
        errors.append(msg)
    elif float(data.get("goal_amount", 0)) <= 0:
        errors.append("Goal amount must be greater than zero.")

    ok, msg = validate_positive_number(data.get("years"), "Target years")
    if not ok:
        errors.append(msg)
    elif float(data.get("years", 0)) <= 0:
        errors.append("Target years must be greater than zero.")
    elif float(data.get("years", 0)) > 75:
        errors.append("Target years seems unrealistically high.")

    ok, msg = validate_positive_number(data.get("current_savings"), "Current savings")
    if not ok:
        errors.append(msg)

    ok, msg = validate_positive_number(data.get("monthly_income"), "Monthly income")
    if not ok:
        errors.append(msg)
    elif float(data.get("monthly_income", 0)) <= 0:
        errors.append("Monthly income must be greater than zero.")

    ok, msg = validate_positive_number(data.get("monthly_expenses"), "Monthly expenses")
    if not ok:
        errors.append(msg)

    if data.get("monthly_income") and data.get("monthly_expenses"):
        try:
            if float(data["monthly_expenses"]) > float(data["monthly_income"]):
                errors.append("Monthly expenses cannot exceed monthly income.")
        except (TypeError, ValueError):
            pass

    ok, msg = validate_percentage(data.get("expected_return"), "Expected annual return", max_value=50)
    if not ok:
        errors.append(msg)

    ok, msg = validate_percentage(data.get("inflation"), "Inflation rate", max_value=30)
    if not ok:
        errors.append(msg)

    ok, msg = validate_positive_number(data.get("current_monthly_investment", 0) or 0, "Current monthly investment")
    if not ok:
        errors.append(msg)

    return errors


def health_score_label(score: float) -> tuple[str, str]:
    """
    Map a 0-100 financial health score to a label and a colour.
    Returns (label, colour_hex).
    """
    if score >= 80:
        return "Excellent", "#1B998B"
    elif score >= 60:
        return "Good", "#2E86AB"
    elif score >= 40:
        return "Average", "#F5A623"
    else:
        return "Poor", "#E74C3C"


def safe_float(value, default: float = 0.0) -> float:
    """Safely coerce a value to float, falling back to a default."""
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default
