from flask import (
    Blueprint,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    session
)

from app.models.subscription import (
    create_subscription,
    get_subscription_by_id,
    get_subscriptions_by_user_id
)

bp = Blueprint('addSubscription', __name__)

# Display Add Subscription Page
@bp.route('/addSubscription')
def tempAddSubscription():

    # Get the logged-in user's ID from the session
    user_id = session.get("user_id")

    # Redirect to login if the user is not authenticated
    if user_id is None:
        return redirect(url_for("auth.login"))

    return render_template('addSubscription.html')

# Handle Add Subscription Submission
@bp.route('/addSubscription', methods=['POST'])
def submitAddSubscription():
    user_id = session.get("user_id")
    if user_id is None:
        return {"error": "Not logged in."}, 401

    # Extract and validate form data
    name = (request.form.get("name") or "").strip()
    price_raw = (request.form.get("price") or "").strip()
    billing_cycle = (request.form.get("cycle") or "Monthly").strip()
    category = (request.form.get("category") or "Other").strip()
    next_billing_date = (request.form.get("billDate") or "").strip()
    cancellation_url = (request.form.get("urlLink") or "").strip() or None
    remind_raw = (request.form.get("remind") or "").strip()
    remind_renewal = bool(remind_raw)

    if not name or not price_raw or not next_billing_date:
        return {"error": "Please fill in Name, Price, and Next Billing Date."}, 400

    try:
        price = float(price_raw)
        if price < 0:
            raise ValueError
    except ValueError:
        return {"error": "Price must be a valid non-negative number."}, 400

    create_subscription(
        user_id=user_id,
        name=name,
        price=price,
        billing_cycle=billing_cycle,
        category=category,
        next_billing_date=next_billing_date,
        cancellation_url=cancellation_url,
        remind_renewal=remind_renewal,
    )

    return {"success": True, "redirect": "/dashboard"}, 201