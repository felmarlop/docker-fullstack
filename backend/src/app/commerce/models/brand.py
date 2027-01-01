from __future__ import annotations

from pathlib import Path

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

from app.core.models import BaseModel


def brand_image_upload_to(instance: Brand, filename: str) -> str:
    if instance.pk is None:
        raise ValueError("Brand must be saved before uploading an image.")

    extension = Path(filename).suffix.lower()
    date = timezone.localdate().strftime("%Y%m%d")
    return f"commerce/brands/brand-{instance.pk}-{date}{extension}"


class Brand(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    image = models.ImageField(
        upload_to=brand_image_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
            ),
        ],
    )
