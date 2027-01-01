from typing import Any

from django.db.models.signals import post_delete
from django.dispatch import receiver

from app.commerce.models import Brand, Product, Supplier


@receiver(post_delete, sender=Brand)
def delete_brand_image(
    sender: Brand,  # noqa: ARG001
    instance: Brand,
    **kwargs: Any,  # noqa: ARG001
) -> None:
    if instance.image:
        instance.image.delete(save=False)


@receiver(post_delete, sender=Product)
def delete_product_image(
    sender: Product,  # noqa: ARG001
    instance: Product,
    **kwargs: Any,  # noqa: ARG001
) -> None:
    if instance.image:
        instance.image.delete(save=False)


@receiver(post_delete, sender=Supplier)
def delete_supplier_image(
    sender: Supplier,  # noqa: ARG001
    instance: Supplier,
    **kwargs: Any,  # noqa: ARG001
) -> None:
    if instance.image:
        instance.image.delete(save=False)
