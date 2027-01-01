from __future__ import annotations

from pathlib import Path

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

from app.core.models import BaseModel


def product_image_upload_to(instance: Product, filename: str) -> str:
    if instance.pk is None:
        raise ValueError("Product must be created before uploading an image.")

    extension = Path(filename).suffix.lower()
    date = timezone.localdate().strftime("%Y%m%d")
    return f"commerce/products/product-{instance.pk}-{date}{extension}"


class Product(BaseModel):
    name = models.CharField(max_length=100)
    sku = models.CharField(max_length=50, unique=True)
    brand = models.ForeignKey(
        "commerce.Brand",
        on_delete=models.SET_NULL,
        related_name="products",
        null=True,
        blank=True,
    )
    image = models.ImageField(
        upload_to=product_image_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
            ),
        ],
    )
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
