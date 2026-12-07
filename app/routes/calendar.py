import calendar
from datetime import date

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

    # Get the month name
    month_name = calendar.month_name[month]

    # Pass calendar data to the template
    return render_template(
        'calendar.html',
        subscriptions=subscriptions,
        weeks=weeks,
        month=month,
        year=year,
        month_name=month_name
    )
