from typing import Any

from rest_framework import serializers

from app.commerce.models import Brand


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = (
            "id",
            "name",
            "description",
            "image",
            "created_at",
            "updated_at",
        )

    def create(self, validated_data: dict[str, Any]) -> Brand:
        image = validated_data.pop("image", None)
        brand = super().create(validated_data)
        if image is not None:
            brand.image = image
            brand.save(update_fields=["image"])
        return brand

    def update(self, instance: Brand, validated_data: dict[str, Any]) -> Brand:
        if "image" in validated_data and instance.image:
            instance.image.delete(save=False)

        return super().update(instance, validated_data)
