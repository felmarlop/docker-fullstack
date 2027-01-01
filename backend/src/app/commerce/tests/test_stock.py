import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from app.commerce.models import Product, Stock, Supplier


@pytest.mark.django_db
def test_stock_crud(staff_api_client: APIClient) -> None:
    product = Product.objects.create(
        name="Widget",
        sku="WIDGET-001",
        description="A test product",
        price="12.50",
    )
    supplier = Supplier.objects.create(
        name="Stock Supplier",
        email="stock-supplier@example.com",
        phone="+34600111223",
        address="Madrid",
    )
    create_response = staff_api_client.post(
        reverse("stock-list"),
        {
            "product": product.pk,
            "supplier": supplier.pk,
            "quantity": 25,
        },
        format="json",
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    stock_id = create_response.data["id"]

    list_response = staff_api_client.get(reverse("stock-list"))
    assert list_response.status_code == status.HTTP_200_OK
    assert stock_id in [item["id"] for item in list_response.data["results"]]

    detail_url = reverse("stock-detail", kwargs={"pk": stock_id})
    detail_response = staff_api_client.get(detail_url)
    assert detail_response.status_code == status.HTTP_200_OK
    assert detail_response.data["product"] == product.pk
    assert detail_response.data["supplier"] == supplier.pk

    update_response = staff_api_client.patch(
        detail_url,
        {"quantity": 30},
        format="json",
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.data["quantity"] == 30

    delete_response = staff_api_client.delete(detail_url)
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT
    assert not Stock.objects.filter(pk=stock_id).exists()
