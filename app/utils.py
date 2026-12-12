"""Formatting helpers shared by routes and Jinja templates."""

from datetime import date, datetime

CUSTOMER_STATUSES = ("Active", "Pending", "Lead", "Inactive")

# Colours used by the dashboard status donut and status pills.
STATUS_COLORS = {
    "Active": "#10b981",
    "Pending": "#f59e0b",
    "Lead": "#6366f1",
    "Inactive": "#94a3b8",
}


def as_date(value):
    """Convert a date/datetime/ISO string into a `date` (or return None)."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def initials(name: str) -> str:
    """Return up to two initials for an avatar, e.g. 'Alice Johnson' -> 'AJ'."""
    parts = [part for part in (name or "").strip().split() if part]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def format_date(value, fmt: str = "%d %b %Y") -> str:
    """Jinja filter: format a date, datetime or ISO string safely."""
    parsed = as_date(value)
    if not parsed:
        return "—"
    if isinstance(value, datetime):
        return value.strftime(fmt)
    return parsed.strftime(fmt)


def avatar_tone(name: str) -> int:
    """Deterministic avatar colour (1-6) based on the customer's name."""
    total = sum(ord(char) for char in (name or "?"))
    return total % 6 + 1


def follow_up_state(value) -> str:
    """Return a CSS state for a follow-up date: overdue/today/soon/later/none."""
    target = as_date(value)
    if not target:
        return "none"
    delta = (target - date.today()).days
    if delta < 0:
        return "overdue"
    if delta == 0:
        return "today"
    if delta <= 7:
        return "soon"
    return "later"


def relative_follow_up(value) -> str:
    """Human friendly label such as '3 days overdue' or 'Due in 2 days'."""
    target = as_date(value)
    if not target:
        return "No follow-up scheduled"
    delta = (target - date.today()).days
    if delta == 0:
        return "Due today"
    if delta == 1:
        return "Due tomorrow"
    if delta > 1:
        return f"Due in {delta} days"
    if delta == -1:
        return "1 day overdue"
    return f"{abs(delta)} days overdue"


def status_class(status: str) -> str:
    """Jinja filter: lowercase status used for CSS classes."""
    return (status or "").strip().lower() or "unknown"


def register_template_helpers(app):
    """Attach filters and globals used by every template."""
    app.jinja_env.filters.update(
        {
            "initials": initials,
            "date": format_date,
            "follow_up_state": follow_up_state,
            "relative_follow_up": relative_follow_up,
            "avatar_tone": avatar_tone,
            "status_class": status_class,
        }
    )
    app.jinja_env.globals.update(
        {
            "CUSTOMER_STATUSES": CUSTOMER_STATUSES,
            "STATUS_COLORS": STATUS_COLORS,
        }
    )
