from typing import Any

from django.db.models import Exists, OuterRef, Q

from app.agentia.api.exceptions import AgentToolError
from app.authentication.models import User
from app.subscription.models import Subscription
from app.subscription.models.choices import SubscriptionStatus

SUBSCRIPTION_STATUS_MAP = {
    "all": None,
    "active": SubscriptionStatus.ACTIVE,
    "pending": SubscriptionStatus.PENDING,
    "canceled": SubscriptionStatus.CANCELED,
    "expired": SubscriptionStatus.EXPIRED,
}

USER_SUBSCRIPTION_STATUS_MAP = {
    **SUBSCRIPTION_STATUS_MAP,
    "no_active": None,
    "never_subscribed": None,
}


def retrieve_user_info(username: str) -> dict:
    user = User.objects.filter(Q(username=username) | Q(email__iexact=username)).first()
    if user is None:
        return {"user_found": False}

    user_subscriptions = Subscription.objects.filter(stripe_customer__user=user)
    return {
        "user_found": True,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "user_subscriptions": list(user_subscriptions.values("name", "plan", "status")),
    }


def get_subscription_stats(
    status: str = "all",
    username: str | None = None,
) -> dict[str, Any]:
    if status not in SUBSCRIPTION_STATUS_MAP:
        raise AgentToolError(
            f"Wrong argument sent for get_subscription_stats: {status}"
        )

    subscriptions = Subscription.objects.all()

    total_subscriptions = subscriptions.count()
    filtered_subscriptions = total_subscriptions
    if status != "all":
        filtered_subscriptions = subscriptions.filter(
            status=SUBSCRIPTION_STATUS_MAP[status]
        ).count()

    resp = {
        "status_filter": status,
        "total_subscriptions": total_subscriptions,
        "filtered_subscriptions": filtered_subscriptions,
    }

    if username:
        resp.update(retrieve_user_info(username))

    return resp


def get_user_stats(
    subscription_status: str = "all",
    username: str | None = None,
) -> dict[str, Any]:
    if subscription_status not in USER_SUBSCRIPTION_STATUS_MAP:
        raise AgentToolError(
            f"Wrong argument sent for get_user_stats: {subscription_status}"
        )

    users = User.objects.all()
    subscriptions = Subscription.objects.filter(stripe_customer__user_id=OuterRef("pk"))

    filtered_users = users

    if subscription_status == "no_active":
        filtered_users = users.filter(
            ~Exists(subscriptions.filter(status=SubscriptionStatus.ACTIVE))
        )

    elif subscription_status == "never_subscribed":
        filtered_users = users.filter(~Exists(subscriptions))

    elif subscription_status != "all":
        filtered_users = users.filter(
            Exists(
                subscriptions.filter(
                    status=USER_SUBSCRIPTION_STATUS_MAP[subscription_status]
                )
            )
        )

    resp = {
        "subscription_status_filter": subscription_status,
        "total_users": users.count(),
        "filtered_users": filtered_users.count(),
    }

    if username:
        resp.update(retrieve_user_info(username))

    return resp


TOOL_HANDLERS = {
    "get_user_stats": get_user_stats,
    "get_subscription_stats": get_subscription_stats,
}
