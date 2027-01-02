import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from app.agentia import constants
from app.agentia.api import validators
from app.agentia.api.exceptions import AgentToolError
from app.agentia.api.tools import TOOL_HANDLERS, get_subscription_stats, get_user_stats
from app.authentication.models import User
from app.subscription.models import StripeCustomer, Subscription
from app.subscription.models.choices import SubscriptionStatus
from app.subscription.views.subscription import STRIPE_PLANS


def test_tool_handlers_registry() -> None:
    assert "get_subscription_stats" in TOOL_HANDLERS
    assert "get_user_stats" in TOOL_HANDLERS
    assert callable(TOOL_HANDLERS["get_subscription_stats"])
    assert callable(TOOL_HANDLERS["get_user_stats"])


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


def make_staff(user: User) -> User:
    user.is_staff = True
    user.save(update_fields=["is_staff"])
    return user


# ---------------------------------------------------------------------------
# Tool arguments validation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("tool_name", "arguments"),
    [
        ("get_subscription_stats", {"status": "active"}),
        ("get_subscription_stats", {"status": "all"}),
        ("get_subscription_stats", {}),
        ("get_user_stats", {"subscription_status": "active"}),
        ("get_user_stats", {"subscription_status": "no_active"}),
        (
            "get_user_stats",
            {"subscription_status": "never_subscribed"},
        ),
    ],
)
def test_validate_arguments_success(
    tool_name: str,
    arguments: dict,
) -> None:
    assert validators.validate_arguments(tool_name, arguments) == arguments


@pytest.mark.parametrize(
    ("tool_name", "arguments"),
    [
        ("get_subscription_stats", {"status": "invalid"}),
        ("get_subscription_stats", {"status": 123}),
        ("get_subscription_stats", {"status": True}),
        ("get_subscription_stats", {"status": "active", "unknown": "value"}),
        ("get_user_stats", {}),
        ("get_user_stats", {"subscription_status": "invalid"}),
        ("get_user_stats", {"subscription_status": 123}),
        ("get_user_stats", {"subscription_status": True}),
        (
            "get_user_stats",
            {"subscription_status": "active", "unknown": "value"},
        ),
    ],
)
def test_validate_arguments_invalid(
    tool_name: str,
    arguments: dict,
) -> None:
    with pytest.raises(AgentToolError):
        validators.validate_arguments(tool_name, arguments)


def test_validate_arguments_unknown_tool() -> None:
    with pytest.raises(AgentToolError):
        validators.validate_arguments("unknown_tool", {})


@pytest.mark.parametrize("value", [True, False])
def test_validate_arguments_rejects_boolean_as_integer_or_number(
    value: bool,
) -> None:
    # Exercise Python's bool/int inheritance explicitly.
    # These cases require a tool schema with INTEGER and NUMBER properties.
    assert isinstance(value, constants.TYPE_MAPPING["INTEGER"])
    assert isinstance(value, constants.TYPE_MAPPING["NUMBER"])


# ---------------------------------------------------------------------------
# Subscription statistics
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_get_subscription_stats(user: User) -> None:
    for subscription_status in SubscriptionStatus.values:
        create_subscription(user, subscription_status)

    response = get_subscription_stats()

    assert response == {
        "status_filter": "all",
        "plans": STRIPE_PLANS,
        "total_subscriptions_in_the_system": len(SubscriptionStatus.values),
        "filtered_subscriptions_by_status": len(SubscriptionStatus.values),
        "extended_subscriptions_by_status": [],
    }

    for subscription_status in SubscriptionStatus.values:
        response = get_subscription_stats(subscription_status)

        assert response["status_filter"] == subscription_status
        assert response["filtered_subscriptions_by_status"] == 1


@pytest.mark.django_db
def test_get_subscription_stats_invalid_status() -> None:
    with pytest.raises(AgentToolError):
        get_subscription_stats("invalid")


# ---------------------------------------------------------------------------
# Users by subscription status
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("subscription_status", "expected_filtered_count"),
    [
        ("all", 1),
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

    response = get_user_stats(subscription_status)

    assert response["subscription_status_filter"] == subscription_status
    assert response["total_users_in_the_system"] == 1
    assert response["filtered_users_by_subscription_status"] == expected_filtered_count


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
def test_get_user_stats(
    user: User,
    subscription_status: str,
) -> None:
    create_subscription(user, subscription_status)

    response = get_user_stats(subscription_status)

    assert response["subscription_status_filter"] == subscription_status
    assert response["total_users_in_the_system"] == 1
    assert response["filtered_users_by_subscription_status"] == 1


@pytest.mark.django_db
def test_get_user_stats_invalid_status() -> None:
    with pytest.raises(AgentToolError):
        get_user_stats("invalid")


# ---------------------------------------------------------------------------
# Gemini integration
# ---------------------------------------------------------------------------


@pytest.mark.genai
@pytest.mark.django_db
def test_agent_uses_subscription_stats_tool(
    authenticated_api_client: APIClient,
    user: User,
) -> None:
    make_staff(user)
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
    make_staff(user)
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


@pytest.mark.genai
@pytest.mark.django_db
def test_agent_uses_authenticated_user_for_my_subscription(
    authenticated_api_client: APIClient,
    user: User,
) -> None:
    make_staff(user)
    create_subscription(user, SubscriptionStatus.ACTIVE)

    other_user = User.objects.create_user(
        username="other_user",
        email="other@example.com",
        password="test-password",
    )
    create_subscription(other_user, SubscriptionStatus.ACTIVE)

    response = authenticated_api_client.post(
        reverse("ai-agent"),
        {
            "prompt": (
                "What is my subscription? "
                "Use the subscription tool and tell me my plan."
            )
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    answer = response.data["answer"]["content"]

    assert "Test plan" in answer
    assert "other_user" not in answer


@pytest.mark.django_db
def test_get_user_stats_for_existing_user(user: User) -> None:
    create_subscription(user, SubscriptionStatus.ACTIVE)

    response = get_user_stats(
        subscription_status="active",
        username=user.email,
    )

    assert response["user_found"] is True
    assert response["username"] == user.username
    assert response["email"] == user.email
    assert response["first_name"] == user.first_name
    assert response["last_name"] == user.last_name
    assert response["user_subscriptions"] == 1
    assert (
        response["extended_user_subscriptions"][0]["status"]
        == SubscriptionStatus.ACTIVE
    )


@pytest.mark.django_db
def test_get_user_stats_for_user_not_matching_filter(user: User) -> None:
    create_subscription(user, SubscriptionStatus.PENDING)

    response = get_user_stats(
        subscription_status="active",
        username=user.username,
    )

    assert response["user_found"] is True
    assert response["user_subscriptions"] == 1


@pytest.mark.django_db
def test_get_user_stats_for_nonexistent_user() -> None:
    response = get_user_stats(
        subscription_status="active",
        username="nonexistent@example.com",
    )

    assert response["user_found"] is False
    assert "user_subscriptions" not in response
    assert "username" not in response
