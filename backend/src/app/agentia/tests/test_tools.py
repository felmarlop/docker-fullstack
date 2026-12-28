import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from app.agentia.api.exceptions import AgentToolError
from app.agentia.api.tools import (
    TOOL_HANDLERS,
    get_subscription_stats,
    get_users_by_subscription_status,
)
from app.authentication.models import User
from app.subscription.models import StripeCustomer, Subscription
from app.subscription.models.choices import SubscriptionStatus


def test_tool_handlers_registry() -> None:
    assert "get_subscription_stats" in TOOL_HANDLERS
    assert "get_users_by_subscription_status" in TOOL_HANDLERS
    assert callable(TOOL_HANDLERS["get_subscription_stats"])
    assert callable(TOOL_HANDLERS["get_users_by_subscription_status"])


def create_subscription(user: User, status: str) -> Subscription:
    stripe_customer, _ = StripeCustomer.objects.get_or_create(
        user=user,
        defaults={"stripe_customer_id": f"cus_{user.pk}"},
    )

    return Subscription.objects.create(
        name="Test subscription",
        plan="Test plan",
        status=status,
        stripe_customer=stripe_customer,
        current_period_start=(
            timezone.now() if status == SubscriptionStatus.ACTIVE else None
        ),
    )


@pytest.mark.django_db
def test_get_subscription_stats(user: User) -> None:
    for subscription_status in SubscriptionStatus.values:
        create_subscription(user, subscription_status)

    response = get_subscription_stats()

    assert response == {
        "status_filter": "all",
        "total_subscriptions": len(SubscriptionStatus.values),
        "filtered_subscriptions": 0,
    }

    for subscription_status in SubscriptionStatus.values:
        response = get_subscription_stats(subscription_status)

        assert response["status_filter"] == subscription_status
        assert response["filtered_subscriptions"] == 1


@pytest.mark.django_db
def test_get_subscription_stats_invalid_status() -> None:
    with pytest.raises(AgentToolError):
        get_subscription_stats("invalid")


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("subscription_status", "expected_filtered_count"),
    [
        ("all", 0),
        ("no_active", 1),
        ("never_subscribed", 1),
    ],
)
def test_get_users_without_active_subscription(
    user: User,
    subscription_status: str,
    expected_filtered_count: int,
) -> None:
    if subscription_status == "no_active":
        create_subscription(user, SubscriptionStatus.PENDING)
    elif subscription_status == "never_subscribed":
        pass

    response = get_users_by_subscription_status(subscription_status)

    assert response["subscription_status_filter"] == subscription_status
    assert response["total_users"] == 1
    assert response["filtered_users"] == expected_filtered_count


@pytest.mark.django_db
@pytest.mark.parametrize(
    "subscription_status",
    [
        "active",
        "pending",
        "canceled",
        "expired",
    ],
)
def test_get_users_by_subscription_status(
    user: User,
    subscription_status: str,
) -> None:
    create_subscription(user, subscription_status)

    response = get_users_by_subscription_status(subscription_status)

    assert response["subscription_status_filter"] == subscription_status
    assert response["total_users"] == 1
    assert response["filtered_users"] == 1


@pytest.mark.django_db
def test_get_users_by_subscription_status_invalid_status() -> None:
    with pytest.raises(AgentToolError):
        get_users_by_subscription_status("invalid")


@pytest.mark.genai
@pytest.mark.django_db
def test_agent_uses_subscription_stats_tool(
    authenticated_api_client: APIClient,
    user: User,
) -> None:
    create_subscription(user, SubscriptionStatus.ACTIVE)

    response = authenticated_api_client.post(
        reverse("ai-agent"),
        {
            "prompt": (
                "Use the subscription statistics tool to count active subscriptions. "
                "Reply with exactly this format: ACTIVE_SUBSCRIPTIONS=<number>"
            ),
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["answer"]["content"] == "ACTIVE_SUBSCRIPTIONS=1"


@pytest.mark.genai
@pytest.mark.django_db
def test_agent_uses_users_by_subscription_status_tool(
    authenticated_api_client: APIClient,
    user: User,
) -> None:
    create_subscription(user, SubscriptionStatus.ACTIVE)

    response = authenticated_api_client.post(
        reverse("ai-agent"),
        {
            "prompt": (
                "Use the user subscription lookup tool to count users "
                "with an active subscription. "
                "Reply with exactly this format: "
                "USERS_WITH_ACTIVE_SUBSCRIPTION=<number>"
            ),
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["answer"]["content"] == "USERS_WITH_ACTIVE_SUBSCRIPTION=1"
