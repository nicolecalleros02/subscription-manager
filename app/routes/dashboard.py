from datetime import date, datetime, timedelta

from flask import Blueprint, redirect, render_template, session, url_for

from app.models.subscription import get_subscriptions_by_user_id
from app.models.user import get_user_by_id


# Initialize blueprint for the dashboard route
bp = Blueprint("dashboard", __name__)


# Display Dashboard Page
@bp.route("/dashboard")
def index():
    # Get the logged-in user's ID from the session
    user_id = session.get("user_id")

    # Redirect to login if the user is not authenticated
    if user_id is None:
        return redirect(url_for("auth.login"))

    # Get subscriptions belonging to the logged-in user
    subscriptions = get_subscriptions_by_user_id(user_id)

    # Check the account-wide preference before looking for upcoming renewals
    user = get_user_by_id(user_id)
    upcoming_renewals = []
    if user and user["notifications_enabled"]:
        upcoming_renewals = _get_upcoming_renewals(subscriptions)

    # Calculate total monthly due
    total_due = _calculate_monthly_due(subscriptions)

    # Get total count of active subscriptions
    subscription_count = len(subscriptions)

    # Pass subscription totals and upcoming reminders to the template
    return render_template(
        "dashboard.html",
        subscriptions=subscriptions,
        total_due=total_due,
        subscription_count=subscription_count,
        upcoming_renewals=upcoming_renewals,
    )


# Helper function to calculate total monthly due from subscriptions
def _calculate_monthly_due(subscriptions, reference_date=None):
    now = reference_date or datetime.now()
    current_year = now.year
    current_month = now.month

    monthly_total = 0.0
    for sub in subscriptions:
        billing_date_str = (sub.get("next_billing_date") or "").strip()
        if not billing_date_str:
            continue

        try:
            billing_date = datetime.strptime(billing_date_str[:10], "%Y-%m-%d")
        except ValueError:
            continue

        if billing_date.year != current_year or billing_date.month != current_month:
            continue

        price = float(sub.get("price") or 0)
        cycle = (sub.get("billing_cycle") or "Monthly").strip().lower()

        if cycle in ("weekly", "week"):
            monthly_total += price * (52.0 / 12.0)
        elif cycle in ("biweekly", "bi-weekly", "every 2 weeks"):
            monthly_total += price * (26.0 / 12.0)
        elif cycle in ("quarterly", "quarter"):
            monthly_total += price / 3.0
        elif cycle in ("yearly", "annual", "annually", "year"):
            monthly_total += price / 12.0
        else:
            monthly_total += price

    return round(monthly_total, 2)


# Find subscriptions with reminders enabled that renew today through seven days from today
def _get_upcoming_renewals(subscriptions, today=None):
    today = today or date.today()
    cutoff = today + timedelta(days=7)
    reminders = []

    for subscription in subscriptions:
        # Respect the reminder preference for this individual subscription
        if not subscription.get("remind_renewal"):
            continue

        # Read the date portion and skip missing or invalid billing dates
        billing_date = (subscription.get("next_billing_date") or "").strip()
        try:
            renewal_date = date.fromisoformat(billing_date[:10])
        except ValueError:
            continue

        # Include both endpoints so renewals due today also appear
        if today <= renewal_date <= cutoff:
            reminders.append({
                "name": subscription["name"],
                "date": renewal_date,
                "days_until": (renewal_date - today).days,
            })

    # Show the soonest renewals first
    return sorted(reminders, key=lambda reminder: reminder["date"])