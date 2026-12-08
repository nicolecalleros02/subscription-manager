from flask import (
    Blueprint,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import check_password_hash

from app.models.subscription import (
    delete_subscription,
    get_subscription_by_id,
    get_subscriptions_by_user_id
)

from app.models.user import get_user_by_id

bp = Blueprint('deleteSubscription', __name__)

# Display Delete Subscription Page
@bp.route('/deleteSubscription')
def tempDeleteSubscription():

    # Get the logged-in user's ID from the session
    user_id = session.get("user_id")

    # Redirect unauthenticated users to login
    if user_id is None:
        return redirect(url_for("auth.login"))

    return render_template('deleteSubscription.html')

# Handle Delete Subscription Submission
@bp.route('/deleteSubscription/confirm')
def confirmDeleteSubscriptionPage():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("auth.login"))

    return render_template('deleteSubscription.html')

@bp.route('/deleteSubscription', methods=['POST'])
def submitDeleteSubscription():
    user_id = session.get("user_id")
    if user_id is None:
        return {"error": "Not logged in."}, 401

    sub_id_raw = (request.form.get("subscription_id") or "").strip()
    name = (request.form.get("name") or "").strip()

    target_sub = None
    subscriptions = get_subscriptions_by_user_id(user_id)

    if sub_id_raw:
        try:
            target_sub = get_subscription_by_id(user_id, int(sub_id_raw))
        except ValueError:
            target_sub = None

    if target_sub is None and name:
        target_sub = next(
            (s for s in subscriptions if (s.get("name") or "").strip().lower() == name.lower()),
            None
        )

    if target_sub is None:
        return {"error": "Please select an existing subscription to delete."}, 404

    # Verify the current password on the server before removing the subscription.
    user = get_user_by_id(user_id)
    password = request.form.get("password", "")
    if not user or not password or not check_password_hash(user["password_hash"], password):
        return {"error": "Incorrect password. Please try again."}, 403

    deleted = delete_subscription(user_id, target_sub["id"])
    if not deleted:
        return {"error": "Could not delete subscription."}, 400

    return {"success": True, "redirect": "/dashboard"}, 200