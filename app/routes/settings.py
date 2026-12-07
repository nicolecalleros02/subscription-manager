from hmac import compare_digest
from secrets import token_urlsafe
from sqlite3 import IntegrityError

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash

from app.models.user import (
    delete_user,
    get_user_by_id,
    update_notifications,
    update_user,
)

bp = Blueprint("settings", __name__)


def validate_csrf_token():
    expected_token = session.get("settings_csrf_token")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not compare_digest(
        expected_token.encode(), submitted_token.encode()
    ):
        abort(400)


@bp.route("/settings", methods=["GET", "POST"])
def settings_page():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        validate_csrf_token()
        enabled = request.form.get("notifications_enabled") == "1"
        update_notifications(user_id, enabled)
        return redirect(url_for("settings.settings_page"))

    if "settings_csrf_token" not in session:
        session["settings_csrf_token"] = token_urlsafe(32)

    return render_template(
        "settings.html",
        user=user,
        notifications_enabled=bool(user["notifications_enabled"]),
        csrf_token=session["settings_csrf_token"],
    )


@bp.post("/settings/account")
def edit_account():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    validate_csrf_token()

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    current_password = request.form.get("current_password", "")

    local_part, separator, domain = email.partition("@")
    valid_email = (
        bool(local_part and separator and domain)
        and "@" not in domain
        and not any(character.isspace() for character in email)
    )

    if not full_name or not valid_email:
        flash("Enter a name and a valid email address.", "account")
    elif not current_password or not check_password_hash(
        user["password_hash"], current_password
    ):
        flash("Incorrect password. Your account changes were not saved.", "account")
    else:
        try:
            update_user(user_id, full_name, email)
        except IntegrityError:
            flash("That email address is already in use.", "account")
        else:
            flash("Account updated.", "account")

    return redirect(url_for("settings.settings_page"))


@bp.post("/settings/account/delete")
def delete_account():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    validate_csrf_token()

    if request.form.get("confirm_delete") != "1":
        flash(
            "Confirm that you want to permanently delete your account.",
            "delete_account",
        )
        return redirect(url_for("settings.settings_page"))

    current_password = request.form.get("current_password", "")
    if not current_password or not check_password_hash(
        user["password_hash"], current_password
    ):
        flash("Incorrect password. Your account was not deleted.", "delete_account")
        return redirect(url_for("settings.settings_page"))

    delete_user(user_id)
    session.clear()
    return redirect(url_for("auth.login"))