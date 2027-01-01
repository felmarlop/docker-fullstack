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


def make_test_image() -> SimpleUploadedFile:
    image_file = BytesIO()
    Image.new("RGB", (1, 1)).save(image_file, format="PNG")

    return SimpleUploadedFile(
        "brand.png",
        image_file.getvalue(),
        content_type="image/png",
    )


@pytest.mark.django_db
def test_brand_crud_and_product_relationship(
    staff_api_client: APIClient,
    tmp_path: Path,
) -> None:
    with override_settings(MEDIA_ROOT=tmp_path):
        create_response = staff_api_client.post(
            reverse("brand-list"),
            {
                "name": "Acme",
                "description": "Acme products",
                "image": make_test_image(),
            },
            format="multipart",
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        brand = Brand.objects.get(pk=create_response.data["id"])
        image_path = Path(brand.image.path)
        assert image_path.exists()
        assert f"brand-{brand.pk}-" in brand.image.name

        list_response = staff_api_client.get(reverse("brand-list"))
        assert list_response.status_code == status.HTTP_200_OK
        assert brand.pk in [item["id"] for item in list_response.data["results"]]

        detail_url = reverse("brand-detail", kwargs={"pk": brand.pk})
        detail_response = staff_api_client.get(detail_url)
        assert detail_response.status_code == status.HTTP_200_OK
        assert detail_response.data["image"]

        update_response = staff_api_client.patch(
            detail_url,
            {"description": "Updated description"},
            format="json",
        )
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.data["description"] == "Updated description"

        product = Product.objects.create(
            name="Widget",
            sku="WIDGET-BRAND",
            description="A branded product",
            price="12.50",
            brand=brand,
        )
        delete_response = staff_api_client.delete(detail_url)
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT
        assert not image_path.exists()

        product.refresh_from_db()
        assert product.brand is None


@pytest.mark.django_db
def test_brand_name_must_be_unique(staff_api_client: APIClient) -> None:
    Brand.objects.create(name="Acme", description="Acme products")

    response = staff_api_client.post(
        reverse("brand-list"),
        {
            "name": "Acme",
            "description": "Duplicate brand",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "name" in response.data
