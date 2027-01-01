from io import BytesIO
from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from app.commerce.models import Supplier
from app.commerce.models.supplier import supplier_image_upload_to


def make_test_image() -> SimpleUploadedFile:
    image_file = BytesIO()
    Image.new("RGB", (1, 1)).save(image_file, format="PNG")

    return SimpleUploadedFile(
        "supplier.png",
        image_file.getvalue(),
        content_type="image/png",
    )


def test_supplier_image_upload_path_requires_saved_supplier() -> None:
    with pytest.raises(ValueError, match="Supplier must be created"):
        supplier_image_upload_to(Supplier(), "supplier.png")


@pytest.mark.django_db
def test_supplier_crud_and_image(
    staff_api_client: APIClient,
    tmp_path: Path,
) -> None:
    with override_settings(MEDIA_ROOT=tmp_path):
        create_response = staff_api_client.post(
            reverse("supplier-list"),
            {
                "name": "Example Supplier",
                "email": "supplier@example.com",
                "phone": "+34600111222",
                "address": "Madrid",
                "image": make_test_image(),
            },
            format="multipart",
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        supplier = Supplier.objects.get(pk=create_response.data["id"])
        image_path = Path(supplier.image.path)
        assert image_path.exists()
        assert f"supplier-{supplier.pk}-" in supplier.image.name

        list_response = staff_api_client.get(reverse("supplier-list"))
        assert list_response.status_code == status.HTTP_200_OK
        assert supplier.pk in [item["id"] for item in list_response.data["results"]]

        detail_url = reverse("supplier-detail", kwargs={"pk": supplier.pk})
        detail_response = staff_api_client.get(detail_url)
        assert detail_response.status_code == status.HTTP_200_OK
        assert detail_response.data["address"] == "Madrid"
        assert detail_response.data["image"]

        update_response = staff_api_client.patch(
            detail_url,
            {
                "phone": "+34600999888",
                "address": "Barcelona",
            },
            format="json",
        )
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.data["phone"] == "+34600999888"
        assert update_response.data["address"] == "Barcelona"

        delete_response = staff_api_client.delete(detail_url)
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT
        assert not Supplier.objects.filter(pk=supplier.pk).exists()
        assert not image_path.exists()
