from flask import Blueprint, render_template, session, redirect, url_for
from app.models.subscription import get_subscriptions_by_user_id
from datetime import datetime


# Initialize blueprint for the dashboard route
bp = Blueprint('dashboard', __name__)

# Display Dashboard Page
@bp.route('/dashboard')
def index():    # Check whether the user is logged in

    # Get the logged-in user's ID from the session
    user_id = session.get("user_id")

    # Redirect to login if the user is not authenticated
    if user_id is None:
        return redirect(url_for("auth.login"))

    # Get subscriptions belonging to the logged-in user
    # Check whether the user is logged in
    user_id = session.get("user_id")

    if user_id is None:
        return redirect(url_for("auth.login"))

    # Get list of subscriptions from db
    subscriptions = get_subscriptions_by_user_id(user_id)

    # Calculate total monthly due
    total_due = _calculate_monthly_due(subscriptions)

    # Get total count of active subscriptions
    subscription_count = len(subscriptions)

    # Pass data to template
    return render_template(
        'dashboard.html',
        subscriptions=subscriptions,
        total_due=total_due,
        subscription_count=subscription_count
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