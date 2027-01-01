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

    qs = Subscription.objects.filter(stripe_customer__user=user)
    return {
        "user_found": True,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "is_staff": user.is_staff,
        "user_subscriptions": qs.count(),
        "extended_user_subscriptions": list(qs.values("name", "plan", "status")),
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
    extended_subscription_data = []
    if status != "all":
        qs = subscriptions.filter(status=SUBSCRIPTION_STATUS_MAP[status])
        filtered_subscriptions = qs.count()
        extended_subscription_data = (
            list(
                qs.values("name", "plan", "status", "stripe_customer__user__username")
            ),
        )

    resp = {
        "total_subscriptions_in_the_system": total_subscriptions,
        "status_filter": status,
        "filtered_subscriptions_by_status": filtered_subscriptions,
        "extended_subscriptions_by_status": extended_subscription_data,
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
        "total_users_in_the_system": users.count(),
        "subscription_status_filter": subscription_status,
        "filtered_users_by_subscription_status": filtered_users.count(),
    }

    if username:
        resp.update(retrieve_user_info(username))

    return resp


TOOL_HANDLERS = {
    "get_user_stats": get_user_stats,
    "get_subscription_stats": get_subscription_stats,
}
