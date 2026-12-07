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
    update_subscription,
    get_subscription_by_id,
    get_subscriptions_by_user_id
)

bp = Blueprint('updateSubscription', __name__)

# Display Update Subscription Page
@bp.route('/updateSubscription')
def tempUpdateSubscription():

    # Get the logged-in user's ID from the session
    user_id = session.get("user_id")

    # Redirect to login if the user is not authenticated
    if user_id is None:
        return redirect(url_for("auth.login"))

    return render_template('updateSubscription.html')

# Existing Subscriptions Endpoint for Update Dropdown
@bp.route('/updateSubscription/items')
def getUpdateSubscriptionItems():
    user_id = session.get("user_id")
    if user_id is None:
        return {"subscriptions": []}, 401

    subscriptions = get_subscriptions_by_user_id(user_id)
    return {"subscriptions": subscriptions}

# Handle Update Subscription Submission
@bp.route('/updateSubscription', methods=['POST'])
def submitUpdateSubscription():
    user_id = session.get("user_id")
    if user_id is None:
        return {"error": "Not logged in."}, 401

    name = (request.form.get("name") or "").strip()
    price_raw = (request.form.get("price") or "").strip()
    billing_cycle = (request.form.get("cycle") or "Monthly").strip()
    category = (request.form.get("category") or "Other").strip()
    next_billing_date = (request.form.get("billDate") or "").strip()
    cancellation_url = (request.form.get("urlLink") or "").strip() or None
    remind_raw = (request.form.get("remind") or "").strip()
    toggle_raw = (request.form.get("remind_renewal_enabled") or "").strip().lower()

    if toggle_raw in ("true", "1", "on", "yes"):
        remind_renewal = True
    elif toggle_raw in ("false", "0", "off", "no"):
        remind_renewal = False
    else:
        remind_renewal = bool(remind_raw)

    if not name or not price_raw or not next_billing_date:
        return {"error": "Please fill in Name, Price, and Next Billing Date."}, 400

    try:
        price = float(price_raw)
        if price < 0:
            raise ValueError
    except ValueError:
        return {"error": "Price must be a valid non-negative number."}, 400

    sub_id_raw = (request.form.get("subscription_id") or "").strip()
    target_sub = None
    subscriptions = get_subscriptions_by_user_id(user_id)

    if sub_id_raw:
        try:
            target_sub = get_subscription_by_id(user_id, int(sub_id_raw))
        except ValueError:
            target_sub = None

    if target_sub is None:
        target_sub = next(
            (s for s in subscriptions if (s.get("name") or "").strip().lower() == name.lower()),
            None
        )

    if target_sub is None:
        return {"error": "Please select an existing subscription to update."}, 404

    updated = update_subscription(
        user_id=user_id,
        subscription_id=target_sub["id"],
        name=name,
        price=price,
        billing_cycle=billing_cycle,
        category=category,
        next_billing_date=next_billing_date,
        cancellation_url=cancellation_url,
        remind_renewal=remind_renewal,
    )

    if not updated:
        return {"error": "Could not update subscription."}, 400

    return {"success": True, "redirect": "/dashboard"}, 200