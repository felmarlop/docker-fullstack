import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from app.agentia.api.api import AgentAPI
from app.authentication.models import User
from app.subscription.models import StripeCustomer, Subscription
from app.subscription.models.choices import SubscriptionStatus


def create_active_subscription(user: User) -> None:
    stripe_customer, _ = StripeCustomer.objects.get_or_create(
        user=user,
        defaults={"stripe_customer_id": f"cus_{user.pk}"},
    )

    Subscription.objects.create(
        name="Test subscription",
        plan="Test plan",
        status=SubscriptionStatus.ACTIVE,
        stripe_customer=stripe_customer,
        current_period_start=timezone.now(),
    )


@pytest.mark.genai
@pytest.mark.django_db
def test_prompt_success(authenticated_api_client: APIClient) -> None:
    prompt = "hello! reply only with `Hello from Gemini!`"
    response = authenticated_api_client.post(
        reverse("ai-agent"),
        {"prompt": prompt},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    assert "prompt" in response.data
    assert "answer" in response.data

    assert response.data["prompt"]["content"] == prompt
    assert response.data["answer"]["content"] == "Hello from Gemini!"


@pytest.mark.genai
@pytest.mark.django_db
def test_prompt_unauthorized(public_api_client: APIClient) -> None:
    response = public_api_client.post(
        reverse("ai-agent"),
        {"prompt": "hello!"},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "detail" in response.data


@pytest.mark.genai
@pytest.mark.django_db
def test_handle_function_calls(user: User) -> None:
    create_active_subscription(user)
    agent = AgentAPI()

    response = agent.chat.send_message(
        "Use get_subscription_stats with status='all'. "
        "After receiving the result, summarize it briefly."
    )

    result = agent._handle_function_calls(user, response)

    assert isinstance(result, str)
    assert result.strip()


@pytest.mark.genai
@pytest.mark.django_db
def test_handle_function_calls_without_tools(user: User) -> None:
    agent = AgentAPI()

    response = agent.chat.send_message("Reply exactly with: NO_TOOLS_REQUIRED")

    result = agent._handle_function_calls(user, response)

    assert result == "NO_TOOLS_REQUIRED"
