"""Customer CRUD, search, detail pages and follow-up tracking."""

import math
import re
from datetime import datetime

import pymysql
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..db import get_cursor
from ..utils import CUSTOMER_STATUSES, as_date

bp = Blueprint("customers", __name__)

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^[0-9+()\-.\s]+$")


# ---------------------------------------------------------------------------
# Form helpers
# ---------------------------------------------------------------------------


def _blank_form() -> dict:
    """Empty values for the add-customer form."""
    return {
        "full_name": "",
        "email": "",
        "phone": "",
        "company": "",
        "status": "Lead",
        "next_follow_up_date": "",
        "address": "",
        "notes": "",
    }


def _form_from_request() -> dict:
    """Read and trim all customer fields from a submitted form."""
    return {
        "full_name": request.form.get("full_name", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "phone": request.form.get("phone", "").strip(),
        "company": request.form.get("company", "").strip(),
        "status": request.form.get("status", "").strip(),
        "next_follow_up_date": request.form.get("next_follow_up_date", "").strip(),
        "address": request.form.get("address", "").strip(),
        "notes": request.form.get("notes", "").strip(),
    }


def _form_from_customer(customer: dict) -> dict:
    """Fill the same form shape from a database row (for edit screens)."""
    follow_up = as_date(customer.get("next_follow_up_date"))
    return {
        "full_name": customer.get("full_name") or "",
        "email": customer.get("email") or "",
        "phone": customer.get("phone") or "",
        "company": customer.get("company") or "",
        "status": customer.get("status") or "Lead",
        "next_follow_up_date": follow_up.isoformat() if follow_up else "",
        "address": customer.get("address") or "",
        "notes": customer.get("notes") or "",
    }


def _validate_customer(form: dict) -> dict:
    """Validate customer input and return a field -> message dictionary."""
    errors = {}

    name = form["full_name"]
    if not name:
        errors["full_name"] = "Please enter the customer's full name."
    elif len(name) < 2:
        errors["full_name"] = "The name must be at least 2 characters long."
    elif len(name) > 100:
        errors["full_name"] = "The name cannot be longer than 100 characters."

    email = form["email"]
    if not email:
        errors["email"] = "Please enter an email address."
    elif len(email) > 150:
        errors["email"] = "The email address cannot be longer than 150 characters."
    elif not EMAIL_PATTERN.match(email):
        errors["email"] = "Enter a valid email address, for example name@company.com."

    phone = form["phone"]
    digits = re.sub(r"\D", "", phone)
    if phone:
        if not PHONE_PATTERN.match(phone):
            errors["phone"] = "Use only numbers, spaces and + ( ) - . in the phone number."
        elif not 7 <= len(digits) <= 15:
            errors["phone"] = "The phone number must contain between 7 and 15 digits."

    if len(form["company"]) > 120:
        errors["company"] = "The company name cannot be longer than 120 characters."

    if form["status"] not in CUSTOMER_STATUSES:
        errors["status"] = "Choose a valid customer status."

    if form["next_follow_up_date"]:
        try:
            datetime.strptime(form["next_follow_up_date"], "%Y-%m-%d")
        except ValueError:
            errors["next_follow_up_date"] = "Enter a valid date (YYYY-MM-DD)."

    if len(form["address"]) > 255:
        errors["address"] = "The address cannot be longer than 255 characters."

    if len(form["notes"]) > 2000:
        errors["notes"] = "Notes cannot be longer than 2,000 characters."

    return errors


def _to_database_values(form: dict) -> dict:
    """Turn validated form strings into values suitable for PyMySQL."""
    return {
        "full_name": form["full_name"],
        "email": form["email"],
        "phone": form["phone"] or None,
        "company": form["company"] or None,
        "status": form["status"],
        "next_follow_up_date": form["next_follow_up_date"] or None,
        "address": form["address"] or None,
        "notes": form["notes"] or None,
    }


def _email_taken(email: str, exclude_id: int | None = None) -> bool:
    """Check for an existing customer with this email address."""
    query = "SELECT id FROM customers WHERE email = %s"
    params = [email]
    if exclude_id is not None:
        query += " AND id <> %s"
        params.append(exclude_id)
    query += " LIMIT 1"
    with get_cursor() as cursor:
        cursor.execute(query, params)
        return cursor.fetchone() is not None


def _get_customer_or_404(customer_id: int) -> dict:
    """Fetch one customer or raise the styled 404 page."""
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
        customer = cursor.fetchone()
    if customer is None:
        abort(404, description="That customer could not be found.")
    return customer


def _render_detail(customer, follow_up_form=None, follow_up_errors=None):
    """Render the detail page with its full follow-up history."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, note, next_follow_up_date, created_at
            FROM follow_ups
            WHERE customer_id = %s
            ORDER BY created_at DESC, id DESC
            """,
            (customer["id"],),
        )
        follow_ups = cursor.fetchall()

    return render_template(
        "customers/detail.html",
        customer=customer,
        follow_ups=follow_ups,
        follow_up_form=follow_up_form or {"note": "", "next_follow_up_date": ""},
        follow_up_errors=follow_up_errors or {},
    )


# ---------------------------------------------------------------------------
# List, search and follow-up overview
# ---------------------------------------------------------------------------


@bp.route("/customers")
def index():
    """List customers with search, status filtering and pagination."""
    query = request.args.get("q", "").strip()[:100]
    status = request.args.get("status", "").strip()
    if status not in CUSTOMER_STATUSES:
        status = ""
    page = max(request.args.get("page", 1, type=int) or 1, 1)
    per_page = current_app.config["CUSTOMERS_PER_PAGE"]

    conditions = []
    params = []
    if query:
        like = f"%{query}%"
        conditions.append(
            "(full_name LIKE %s OR email LIKE %s OR phone LIKE %s OR company LIKE %s)"
        )
        params.extend([like, like, like, like])
    if status:
        conditions.append("status = %s")
        params.append(status)
    where_sql = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    with get_cursor() as cursor:
        cursor.execute(f"SELECT COUNT(*) AS total FROM customers {where_sql}", params)
        total = int(cursor.fetchone()["total"] or 0)

        total_pages = max(math.ceil(total / per_page), 1)
        page = min(page, total_pages)
        offset = (page - 1) * per_page

        cursor.execute(
            f"""
            SELECT c.id, c.full_name, c.email, c.phone, c.company, c.status,
                   c.next_follow_up_date, c.created_at,
                   (SELECT COUNT(*) FROM follow_ups f WHERE f.customer_id = c.id) AS follow_up_count
            FROM customers c
            {where_sql}
            ORDER BY c.created_at DESC, c.id DESC
            LIMIT %s OFFSET %s
            """,
            params + [per_page, offset],
        )
        customers = cursor.fetchall()

    return render_template(
        "customers/index.html",
        customers=customers,
        query=query,
        status=status,
        total=total,
        page=page,
        total_pages=total_pages,
        first_row=offset + 1 if total else 0,
        last_row=min(offset + per_page, total),
        page_numbers=range(max(1, page - 2), min(total_pages, page + 2) + 1),
    )


@bp.route("/follow-ups")
def follow_ups():
    """Show every scheduled follow-up, filtered by how soon it is due."""
    scope = request.args.get("scope", "all")
    if scope not in {"all", "overdue", "today", "week"}:
        scope = "all"

    base_conditions = ["status <> 'Inactive'", "next_follow_up_date IS NOT NULL"]
    scope_conditions = {
        "overdue": ["next_follow_up_date < CURDATE()"],
        "today": ["next_follow_up_date = CURDATE()"],
        "week": ["next_follow_up_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)"],
        "all": [],
    }
    conditions = base_conditions + scope_conditions[scope]

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                COALESCE(SUM(next_follow_up_date < CURDATE()), 0) AS overdue,
                COALESCE(SUM(next_follow_up_date = CURDATE()), 0) AS due_today,
                COALESCE(SUM(
                    next_follow_up_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)
                ), 0) AS due_week,
                COALESCE(SUM(next_follow_up_date IS NOT NULL), 0) AS scheduled
            FROM customers
            WHERE status <> 'Inactive'
            """
        )
        summary = {key: int(value or 0) for key, value in cursor.fetchone().items()}

        cursor.execute(
            f"""
            SELECT c.id, c.full_name, c.email, c.phone, c.company, c.status,
                   c.next_follow_up_date,
                   DATEDIFF(c.next_follow_up_date, CURDATE()) AS days_left
            FROM customers c
            WHERE {' AND '.join(conditions)}
            ORDER BY c.next_follow_up_date ASC, c.full_name ASC
            LIMIT 200
            """
        )
        follow_up_customers = cursor.fetchall()

    return render_template(
        "customers/follow_ups.html",
        customers=follow_up_customers,
        summary=summary,
        scope=scope,
    )


# ---------------------------------------------------------------------------
# Create, read, update, delete
# ---------------------------------------------------------------------------


@bp.route("/customers/new", methods=["GET", "POST"])
def create():
    """Add a customer with server-side validation."""
    form = _blank_form()
    errors = {}

    if request.method == "POST":
        form = _form_from_request()
        errors = _validate_customer(form)

        if "email" not in errors and _email_taken(form["email"]):
            errors["email"] = "Another customer already uses this email address."

        if errors:
            flash("Please correct the highlighted fields and try again.", "error")
        else:
            values = _to_database_values(form)
            try:
                with get_cursor(commit=True) as cursor:
                    cursor.execute(
                        """
                        INSERT INTO customers
                            (full_name, email, phone, company, status,
                             next_follow_up_date, address, notes)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            values["full_name"],
                            values["email"],
                            values["phone"],
                            values["company"],
                            values["status"],
                            values["next_follow_up_date"],
                            values["address"],
                            values["notes"],
                        ),
                    )
                    new_id = cursor.lastrowid
            except pymysql.err.IntegrityError as error:
                if error.args and error.args[0] == 1062:
                    errors["email"] = "Another customer already uses this email address."
                    flash("That email address is already in use.", "error")
                else:
                    raise
            else:
                flash(f"{form['full_name']} was added to your customer list.", "success")
                return redirect(url_for("customers.detail", customer_id=new_id))

    return render_template("customers/form.html", form=form, errors=errors, customer=None)


@bp.route("/customers/<int:customer_id>")
def detail(customer_id: int):
    """Display a single customer and their follow-up timeline."""
    customer = _get_customer_or_404(customer_id)
    return _render_detail(customer)


@bp.route("/customers/<int:customer_id>/edit", methods=["GET", "POST"])
def edit(customer_id: int):
    """Update an existing customer record."""
    customer = _get_customer_or_404(customer_id)
    form = _form_from_customer(customer)
    errors = {}

    if request.method == "POST":
        form = _form_from_request()
        errors = _validate_customer(form)

        if "email" not in errors and _email_taken(form["email"], exclude_id=customer_id):
            errors["email"] = "Another customer already uses this email address."

        if errors:
            flash("Please correct the highlighted fields and try again.", "error")
        else:
            values = _to_database_values(form)
            try:
                with get_cursor(commit=True) as cursor:
                    cursor.execute(
                        """
                        UPDATE customers
                        SET full_name = %s,
                            email = %s,
                            phone = %s,
                            company = %s,
                            status = %s,
                            next_follow_up_date = %s,
                            address = %s,
                            notes = %s
                        WHERE id = %s
                        """,
                        (
                            values["full_name"],
                            values["email"],
                            values["phone"],
                            values["company"],
                            values["status"],
                            values["next_follow_up_date"],
                            values["address"],
                            values["notes"],
                            customer_id,
                        ),
                    )
            except pymysql.err.IntegrityError as error:
                if error.args and error.args[0] == 1062:
                    errors["email"] = "Another customer already uses this email address."
                    flash("That email address is already in use.", "error")
                else:
                    raise
            else:
                flash(f"Changes to {form['full_name']} were saved.", "success")
                return redirect(url_for("customers.detail", customer_id=customer_id))

    return render_template(
        "customers/form.html", form=form, errors=errors, customer=customer
    )


@bp.route("/customers/<int:customer_id>/delete", methods=["POST"])
def delete(customer_id: int):
    """Delete a customer; follow-up history is removed by ON DELETE CASCADE."""
    customer = _get_customer_or_404(customer_id)

    with get_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM customers WHERE id = %s", (customer_id,))

    flash(f"{customer['full_name']} was deleted.", "success")
    return redirect(url_for("customers.index"))


# ---------------------------------------------------------------------------
# Follow-up notes
# ---------------------------------------------------------------------------


@bp.route("/customers/<int:customer_id>/follow-ups", methods=["POST"])
def log_follow_up(customer_id: int):
    """Save a follow-up note and update the customer's next follow-up date."""
    customer = _get_customer_or_404(customer_id)
    form = {
        "note": request.form.get("note", "").strip(),
        "next_follow_up_date": request.form.get("next_follow_up_date", "").strip(),
    }
    errors = {}

    if not form["note"]:
        errors["note"] = "Write a short note about the conversation."
    elif len(form["note"]) > 2000:
        errors["note"] = "The note cannot be longer than 2,000 characters."

    next_date = None
    if form["next_follow_up_date"]:
        try:
            datetime.strptime(form["next_follow_up_date"], "%Y-%m-%d")
            next_date = form["next_follow_up_date"]
        except ValueError:
            errors["next_follow_up_date"] = "Enter a valid date (YYYY-MM-DD)."

    if errors:
        flash("The follow-up could not be saved. Check the form below.", "error")
        return _render_detail(customer, follow_up_form=form, follow_up_errors=errors)

    # Both writes belong together: the note is the history, the customer row
    # holds the next action used by the dashboard.
    with get_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO follow_ups (customer_id, note, next_follow_up_date)
            VALUES (%s, %s, %s)
            """,
            (customer_id, form["note"], next_date),
        )
        cursor.execute(
            "UPDATE customers SET next_follow_up_date = %s WHERE id = %s",
            (next_date, customer_id),
        )

    flash(f"Follow-up logged for {customer['full_name']}.", "success")
    return redirect(url_for("customers.detail", customer_id=customer_id))
