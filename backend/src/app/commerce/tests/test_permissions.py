import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

COMMERCE_ROUTES = (
    ("brand-list", "brand-detail"),
    ("product-list", "product-detail"),
    ("supplier-list", "supplier-detail"),
    ("stock-list", "stock-detail"),
)


@pytest.mark.parametrize(
    ("list_route", "detail_route"),
    COMMERCE_ROUTES,
)
def test_commerce_endpoints_require_authentication(
    public_api_client: APIClient,
    list_route: str,
    detail_route: str,
) -> None:
    list_response = public_api_client.get(reverse(list_route))
    detail_response = public_api_client.get(reverse(detail_route, kwargs={"pk": 1}))

    assert list_response.status_code == status.HTTP_401_UNAUTHORIZED
    assert detail_response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("list_route", "detail_route"),
    COMMERCE_ROUTES,
)
def test_authenticated_nonstaff_users_are_read_only(
    authenticated_api_client: APIClient,
    list_route: str,
    detail_route: str,
) -> None:
    list_url = reverse(list_route)
    detail_url = reverse(detail_route, kwargs={"pk": 9999})

    assert authenticated_api_client.get(list_url).status_code == status.HTTP_200_OK
    assert (
        authenticated_api_client.get(detail_url).status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert (
        authenticated_api_client.post(list_url, {}, format="json").status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert (
        authenticated_api_client.patch(detail_url, {}, format="json").status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert (
        authenticated_api_client.delete(detail_url).status_code
        == status.HTTP_403_FORBIDDEN
    )


@pytest.mark.django_db
def test_staff_can_create_update_and_delete(
    staff_api_client: APIClient,
) -> None:
    create_response = staff_api_client.post(
        reverse("brand-list"),
        {
            "name": "Acme",
            "description": "Acme products",
        },
        format="json",
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    detail_url = reverse("brand-detail", kwargs={"pk": create_response.data["id"]})

    update_response = staff_api_client.patch(
        detail_url,
        {"description": "Updated description"},
        format="json",
    )
    assert update_response.status_code == status.HTTP_200_OK

    delete_response = staff_api_client.delete(detail_url)
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT
