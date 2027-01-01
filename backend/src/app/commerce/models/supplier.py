from __future__ import annotations

from pathlib import Path

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

from app.core.models import BaseModel


def supplier_image_upload_to(instance: Supplier, filename: str) -> str:
    if instance.pk is None:
        raise ValueError("Supplier must be created before uploading an image.")

    extension = Path(filename).suffix.lower()
    date = timezone.localdate().strftime("%Y%m%d")
    return f"commerce/suppliers/supplier-{instance.pk}-{date}{extension}"


class Supplier(BaseModel):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    image = models.ImageField(
        upload_to=supplier_image_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
            ),
        ],
    )
