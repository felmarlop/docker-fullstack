from typing import Any

from rest_framework import serializers

from app.commerce.models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "sku",
            "brand",
            "image",
            "description",
            "price",
            "created_at",
            "updated_at",
        )

    def create(self, validated_data: dict[str, Any]) -> Product:
        image = validated_data.pop("image", None)
        product = super().create(validated_data)
        if image is not None:
            product.image = image
            product.save(update_fields=["image"])
        return product

    def update(
        self,
        instance: Product,
        validated_data: dict[str, Any],
    ) -> Product:
        if "image" in validated_data and instance.image:
            instance.image.delete(save=False)

        return super().update(instance, validated_data)
