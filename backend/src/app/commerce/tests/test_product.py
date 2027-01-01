from io import BytesIO
from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from app.commerce.models import Brand, Product
from app.commerce.models.product import product_image_upload_to


def make_test_image(
    name: str,
    color: tuple[int, int, int] = (0, 0, 0),
) -> SimpleUploadedFile:
    image_file = BytesIO()
    Image.new("RGB", (1, 1), color=color).save(image_file, format="PNG")

    return SimpleUploadedFile(
        name,
        image_file.getvalue(),
        content_type="image/png",
    )


def test_product_image_upload_path_requires_saved_product() -> None:
    with pytest.raises(ValueError, match="Product must be created"):
        product_image_upload_to(Product(), "product.png")


@pytest.mark.django_db
def test_product_crud(staff_api_client: APIClient) -> None:
    brand = Brand.objects.create(name="Acme", description="Acme products")
    create_response = staff_api_client.post(
        reverse("product-list"),
        {
            "name": "Widget",
            "sku": "WIDGET-001",
            "brand": brand.pk,
            "description": "A test product",
            "price": "12.50",
        },
        format="json",
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    product_id = create_response.data["id"]
    assert create_response.data["brand"] == brand.pk

    list_response = staff_api_client.get(reverse("product-list"))
    assert list_response.status_code == status.HTTP_200_OK
    assert product_id in [item["id"] for item in list_response.data["results"]]

    detail_url = reverse("product-detail", kwargs={"pk": product_id})
    detail_response = staff_api_client.get(detail_url)
    assert detail_response.status_code == status.HTTP_200_OK
    assert detail_response.data["name"] == "Widget"

    update_response = staff_api_client.patch(
        detail_url,
        {"name": "Updated Widget"},
        format="json",
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.data["name"] == "Updated Widget"

    delete_response = staff_api_client.delete(detail_url)
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT
    assert not Product.objects.filter(pk=product_id).exists()


@pytest.mark.django_db
def test_product_sku_must_be_unique(staff_api_client: APIClient) -> None:
    product = Product.objects.create(
        name="Widget",
        sku="WIDGET-001",
        description="A test product",
        price="12.50",
    )

    response = staff_api_client.post(
        reverse("product-list"),
        {
            "name": "Duplicate Widget",
            "sku": product.sku,
            "description": "Another product",
            "price": "10.00",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "sku" in response.data


@pytest.mark.django_db
def test_product_image_upload_and_replacement(
    staff_api_client: APIClient,
    tmp_path: Path,
) -> None:
    with override_settings(MEDIA_ROOT=tmp_path):
        create_response = staff_api_client.post(
            reverse("product-list"),
            {
                "name": "Widget",
                "sku": "WIDGET-IMAGE",
                "description": "A test product",
                "price": "12.50",
                "image": make_test_image("product.png"),
            },
            format="multipart",
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        product = Product.objects.get(pk=create_response.data["id"])
        original_image_path = Path(product.image.path)
        assert original_image_path.exists()
        assert "/commerce/products/" in create_response.data["image"]
        assert f"product-{product.pk}-" in product.image.name
        original_image_contents = original_image_path.read_bytes()

        update_response = staff_api_client.patch(
            reverse("product-detail", kwargs={"pk": product.pk}),
            {
                "image": make_test_image(
                    "replacement.png",
                    color=(255, 0, 0),
                ),
            },
            format="multipart",
        )
        assert update_response.status_code == status.HTTP_200_OK
        product.refresh_from_db()
        assert original_image_path.exists()
        assert original_image_path.read_bytes() != original_image_contents
        assert Path(product.image.path).exists()

        delete_response = staff_api_client.delete(
            reverse("product-detail", kwargs={"pk": product.pk})
        )
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT
        assert not Path(product.image.path).exists()
