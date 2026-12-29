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


def check_request_user(user: str) -> User | None:
    return User.objects.filter(Q(username=user) | Q(email__iexact=user)).first()


def get_subscription_stats(
    status: str = "all",
    user: str | None = None,
) -> dict[str, Any]:
    if status not in SUBSCRIPTION_STATUS_MAP:
        raise AgentToolError(
            f"Wrong argument sent for get_subscription_stats: {status}"
        )

    subscriptions = Subscription.objects.all()

    resp = {
        "status_filter": status,
        "total_subscriptions": subscriptions.count(),
        "filtered_subscriptions": (
            subscriptions.filter(status=SUBSCRIPTION_STATUS_MAP[status]).count()
            if status != "all"
            else 0
        ),
    }

    if user:
        target_user = check_request_user(user)

        if target_user is None:
            resp.update({"user_found": False})
        else:
            user_subscriptions = subscriptions.filter(stripe_customer__user=target_user)

            resp.update(
                {
                    "user_found": True,
                    "username": target_user.username,
                    "email": target_user.email,
                    "user_subscriptions": list(
                        user_subscriptions.values("name", "plan", "status")
                    ),
                }
            )

    return resp


def get_user_stats(
    subscription_status: str = "all",
    user: str | None = None,
) -> dict[str, Any]:
    if subscription_status not in USER_SUBSCRIPTION_STATUS_MAP:
        raise AgentToolError(
            f"Wrong argument sent for get_user_stats: {subscription_status}"
        )

    users = User.objects.all()
    subscriptions = Subscription.objects.filter(stripe_customer__user_id=OuterRef("pk"))

    filtered_users = None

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
        "filtered_users": filtered_users.count() if filtered_users is not None else 0,
    }

    if user:
        target_user = check_request_user(user)

        if target_user is None:
            resp.update({"user_found": False})
        else:
            user_subscriptions = Subscription.objects.filter(
                stripe_customer__user=target_user
            )
            resp.update(
                {
                    "user_found": True,
                    "username": target_user.username,
                    "email": target_user.email,
                    "first_name": target_user.first_name,
                    "last_name": target_user.last_name,
                    "user_subscriptions": list(
                        user_subscriptions.values("name", "plan", "status")
                    ),
                }
            )

    return resp


TOOL_HANDLERS = {
    "get_user_stats": get_user_stats,
    "get_subscription_stats": get_subscription_stats,
}
