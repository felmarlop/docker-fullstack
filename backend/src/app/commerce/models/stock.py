from django.db import models

from app.core.models import BaseModel


class Stock(BaseModel):
    product = models.ForeignKey(
        "commerce.Product",
        on_delete=models.CASCADE,
        related_name="stocks",
    )
    supplier = models.ForeignKey(
        "commerce.Supplier",
        on_delete=models.CASCADE,
        related_name="stocks",
    )
    quantity = models.IntegerField()
