from django.db.models import Exists, OuterRef

from app.agentia.api.exceptions import AgentToolError
from app.authentication.models import User
from app.subscription.models import Subscription
from app.subscription.models.choices import SubscriptionStatus


def get_subscription_stats(status: str = "all") -> dict:
    status_map = {
        "all": None,
        "active": SubscriptionStatus.ACTIVE,
        "pending": SubscriptionStatus.PENDING,
        "canceled": SubscriptionStatus.CANCELED,
        "expired": SubscriptionStatus.EXPIRED,
    }

    if status not in status_map:
        raise AgentToolError(
            f"Wrong argument sent for get_subscription_stats: {status}"
        )

    subscriptions = Subscription.objects.all()

    resp = {
        "status_filter": status,
        "total_subscriptions": subscriptions.count(),
        "filtered_subscriptions": 0,
    }
    if status != "all":
        resp["filtered_subscriptions"] = Subscription.objects.filter(
            status=status_map[status]
        ).count()
    return resp


def get_users_by_subscription_status(subscription_status: str = "all") -> dict:
    status_map = {
        "all": None,
        "no_active": None,
        "never_subscribed": None,
        "active": SubscriptionStatus.ACTIVE,
        "pending": SubscriptionStatus.PENDING,
        "canceled": SubscriptionStatus.CANCELED,
        "expired": SubscriptionStatus.EXPIRED,
    }

    if subscription_status not in status_map:
        raise AgentToolError(
            "Wrong argument sent for get_user_by_subscription_status: "
            f"{subscription_status}"
        )

    users = User.objects.all()
    subscriptions = Subscription.objects.filter(stripe_customer__user_id=OuterRef("pk"))

    filtered_users = None
    resp = {
        "subscription_status_filter": subscription_status,
        "total_users": users.count(),
        "filtered_users": 0,
    }

    if subscription_status == "no_active":
        filtered_users = users.filter(
            ~Exists(subscriptions.filter(status=SubscriptionStatus.ACTIVE))
        )

    elif subscription_status == "never_subscribed":
        filtered_users = users.filter(~Exists(subscriptions))

    elif subscription_status != "all":
        filtered_users = users.filter(
            Exists(subscriptions.filter(status=status_map[subscription_status]))
        )

    if filtered_users is not None:
        resp["filtered_users"] = filtered_users.count()

    return resp


TOOL_HANDLERS = {
    "get_subscription_stats": get_subscription_stats,
    "get_users_by_subscription_status": get_users_by_subscription_status,
}
