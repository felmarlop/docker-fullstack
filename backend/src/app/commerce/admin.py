from collections.abc import Sequence

from django.contrib import admin
from django.db.models import Model
from django.http import HttpRequest

from app.commerce.models import Brand, Product, Stock, Supplier


class BaseModelAdmin(admin.ModelAdmin):
    timestamp_fields = ("created_at", "updated_at")
    readonly_fields = timestamp_fields

    def get_fields(
        self,
        request: HttpRequest,
        obj: Model | None = None,
    ) -> list[str | Sequence[str]]:
        fields = super().get_fields(request, obj)
        return [
            *fields,
            *(field for field in self.timestamp_fields if field not in fields),
        ]


@admin.register(Brand)
class BrandAdmin(BaseModelAdmin):
    list_display = ("id", "name", "image", "created_at")
    search_fields = ("name", "description")
    fields = ("name", "description", "image")
    ordering = ("name",)


@admin.register(Product)
class ProductAdmin(BaseModelAdmin):
    list_display = ("id", "name", "sku", "brand__name", "price", "image")
    list_filter = ("brand__name",)
    search_fields = ("name", "sku", "brand__name")
    fields = (
        "name",
        "sku",
        "brand",
        "image",
        "description",
        "price",
    )
    ordering = ("name",)


@admin.register(Supplier)
class SupplierAdmin(BaseModelAdmin):
    list_display = ("id", "name", "email", "phone", "image")
    search_fields = ("name", "email", "phone", "address")
    fields = (
        "name",
        "email",
        "phone",
        "address",
        "image",
    )
    ordering = ("name",)


@admin.register(Stock)
class StockAdmin(BaseModelAdmin):
    list_display = ("id", "product__sku", "supplier__name", "quantity", "updated_at")
    list_filter = ("supplier__name", "product__brand__name")
    search_fields = (
        "product__name",
        "product__sku",
        "supplier__name",
        "supplier__email",
    )
    fields = (
        "product",
        "supplier",
        "quantity",
    )
    ordering = ("product__name", "supplier__name")
