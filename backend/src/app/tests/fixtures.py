import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from app.authentication.models import User
from app.subscription.models import StripeCustomer
from app.tests.mocks import *  # noqa


@pytest.fixture
def user() -> User:
    u = User.objects.create_user(
        username="fmartin",
        email="fmartin@test.com",
        phone="+34600111222",
        password="password123",
    )

    StripeCustomer.objects.create(
        user=u,
        stripe_customer_id="cus_test",
    )

    return u


@pytest.fixture
def user_no_password() -> User:
    user = User.objects.create_user(
        username="fmartin",
        email="fmartin@test.com",
        phone="+34600111222",
    )
    user.set_unusable_password()
    user.save(update_fields=["password"])
    return user


@pytest.fixture
def public_api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def authenticated_api_client(user: User) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    return client


@pytest.fixture
def staff_api_client(
    authenticated_api_client: APIClient,
    user: User,
) -> APIClient:
    user.is_staff = True
    user.save(update_fields=["is_staff"])
    return authenticated_api_client


@pytest.fixture
def authenticated_api_client_no_password(user_no_password: User) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user_no_password)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    return client
