import calendar
from datetime import date
from datetime import date, datetime

from flask import Blueprint, render_template, session, redirect, url_for, request
from app.models.subscription import get_subscriptions_by_user_id

# Initialize blueprint for the calendar route
bp = Blueprint('calendar', __name__)


# Display Calendar Page
@bp.route('/calendar')
def index():
    # Check whether the user is logged in
    user_id = session.get("user_id")

    if user_id is None:
        return redirect(url_for("auth.login"))

    # Get subscriptions belonging to the logged-in user
    subscriptions = get_subscriptions_by_user_id(user_id)

    # Get the selected month and year
    today = date.today()

    try:
        year = int(request.args.get("year", today.year))
        month = int(request.args.get("month", today.month))

        if not 1 <= year <= 9999 or not 1 <= month <= 12:
            raise ValueError
    except (TypeError, ValueError):
        year = today.year
        month = today.month

    # Generate calendar weeks, starting on Sunday
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdatescalendar(year, month)

    subscription_events = {}
    
    for sub in subscriptions:
        billing_date = sub.get("next_billing_date")

        if not billing_date:
            continue

        try:
            bill_date = datetime.strptime(
            billing_date[:10],
            "%Y-%m-%d"
            ).date()

            cycle = (sub.get("billing_cycle") or "Monthly").lower()

            for week in weeks:
                for day in week:

                    if day < bill_date:
                        continue

                    should_show = False

                    # Monthly
                    if cycle == "monthly":
                        should_show = (day.day == bill_date.day)

                    # Weekly
                    elif cycle == "weekly":
                        should_show = ((day - bill_date).days % 7 == 0)

                    # Yearly
                    elif cycle in ("yearly", "annual"):
                        should_show = (
                            day.month == bill_date.month and
                            day.day == bill_date.day
                        )

                    # Quarterly
                    elif cycle == "quarterly":
                        month_difference = (
                            (day.year - bill_date.year) * 12 +
                            (day.month - bill_date.month)
                        )

                        should_show = (
                            day.day == bill_date.day and
                            month_difference % 3 == 0
                        )

                    if should_show:

                        if day not in subscription_events:
                            subscription_events[day] = []

                        subscription_events[day].append({
                            "name": sub.get("name"),
                            "price": sub.get("price")
                        })

        except ValueError:
            continue

    # Get the month name
    month_name = calendar.month_name[month]

    # Pass calendar data to the template
    return render_template(
        'calendar.html',
        subscriptions=subscriptions,
        weeks=weeks,
        month=month,
        year=year,
        month_name=month_name,
        subscription_events=subscription_events
    )
