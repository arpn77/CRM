"""Dashboard overview: headline metrics, growth chart and activity lists."""

from datetime import date

from flask import Blueprint, render_template

from ..db import get_cursor
from ..utils import CUSTOMER_STATUSES, STATUS_COLORS

bp = Blueprint("dashboard", __name__)


def _month_start(reference: date, offset: int) -> date:
    """Return the first day of a month `offset` months from `reference`."""
    index = reference.year * 12 + reference.month - 1 + offset
    return date(index // 12, index % 12 + 1, 1)


@bp.route("/")
def index():
    """Render the CRM dashboard using live aggregate queries."""
    today = date.today()
    first_chart_month = _month_start(today, -5)

    with get_cursor() as cursor:
        # One query powers all four headline cards. MySQL evaluates each boolean
        # expression as 1 or 0, which SUM() turns into a count.
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(status = 'Active'), 0) AS active,
                COALESCE(SUM(
                    next_follow_up_date IS NOT NULL
                    AND next_follow_up_date <= CURDATE()
                    AND status <> 'Inactive'
                ), 0) AS pending_follow_ups,
                COALESCE(SUM(
                    YEAR(created_at) = YEAR(CURDATE())
                    AND MONTH(created_at) = MONTH(CURDATE())
                ), 0) AS new_this_month
            FROM customers
            """
        )
        stats = cursor.fetchone()

        # Customer growth over the last six months.
        cursor.execute(
            """
            SELECT DATE_FORMAT(created_at, '%%Y-%%m') AS month_key, COUNT(*) AS total
            FROM customers
            WHERE created_at >= %s
            GROUP BY month_key
            ORDER BY month_key
            """,
            (first_chart_month,),
        )
        monthly_counts = {row["month_key"]: row["total"] for row in cursor.fetchall()}

        # Customers added most recently.
        cursor.execute(
            """
            SELECT id, full_name, email, company, status, created_at
            FROM customers
            ORDER BY created_at DESC, id DESC
            LIMIT 5
            """
        )
        recent_customers = cursor.fetchall()

        # Follow-ups that are due within the next seven days (or overdue).
        cursor.execute(
            """
            SELECT id, full_name, company, status, next_follow_up_date,
                   DATEDIFF(next_follow_up_date, CURDATE()) AS days_left
            FROM customers
            WHERE next_follow_up_date IS NOT NULL
              AND next_follow_up_date <= DATE_ADD(CURDATE(), INTERVAL 7 DAY)
              AND status <> 'Inactive'
            ORDER BY next_follow_up_date ASC, full_name ASC
            LIMIT 5
            """
        )
        upcoming_follow_ups = cursor.fetchall()

        # Status breakdown for the donut chart.
        cursor.execute("SELECT status, COUNT(*) AS total FROM customers GROUP BY status")
        status_counts = {row["status"]: row["total"] for row in cursor.fetchall()}

    total = int(stats["total"] or 0)
    active = int(stats["active"] or 0)
    pending = int(stats["pending_follow_ups"] or 0)
    new_this_month = int(stats["new_this_month"] or 0)
    active_percent = round((active / total) * 100) if total else 0

    # Build the chart series, filling months that have no customers with 0.
    chart = []
    for offset in range(-5, 1):
        month = _month_start(today, offset)
        key = month.strftime("%Y-%m")
        count = int(monthly_counts.get(key, 0))
        chart.append(
            {
                "label": month.strftime("%b"),
                "full_label": month.strftime("%B %Y"),
                "count": count,
                "height": 0,
            }
        )

    max_count = max((item["count"] for item in chart), default=0) or 1
    for item in chart:
        item["height"] = round((item["count"] / max_count) * 100, 1)

    # Build the CSS conic-gradient for the status donut.
    status_summary = []
    gradient_stops = []
    running = 0.0
    for status in CUSTOMER_STATUSES:
        count = int(status_counts.get(status, 0))
        percent = round((count / total) * 100, 1) if total else 0
        color = STATUS_COLORS[status]
        if total and count:
            start = running
            running += (count / total) * 100
            gradient_stops.append(f"{color} {start:.2f}% {running:.2f}%")
        status_summary.append(
            {"name": status, "count": count, "percent": percent, "color": color}
        )

    if gradient_stops:
        donut_gradient = f"conic-gradient({', '.join(gradient_stops)})"
    else:
        donut_gradient = "conic-gradient(#e7eaf3 0% 100%)"

    return render_template(
        "dashboard.html",
        stats={
            "total": total,
            "active": active,
            "pending_follow_ups": pending,
            "new_this_month": new_this_month,
        },
        active_percent=active_percent,
        chart=chart,
        chart_total=sum(item["count"] for item in chart),
        status_summary=status_summary,
        donut_gradient=donut_gradient,
        recent_customers=recent_customers,
        upcoming_follow_ups=upcoming_follow_ups,
    )
