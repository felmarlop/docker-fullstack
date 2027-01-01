from typing import Any

from rest_framework import serializers

from app.commerce.models import Supplier


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = (
            "id",
            "name",
            "email",
            "phone",
            "address",
            "image",
            "created_at",
            "updated_at",
        )

    def create(self, validated_data: dict[str, Any]) -> Supplier:
        image = validated_data.pop("image", None)
        supplier = super().create(validated_data)
        if image is not None:
            supplier.image = image
            supplier.save(update_fields=["image"])
        return supplier

    def update(
        self,
        instance: Supplier,
        validated_data: dict[str, Any],
    ) -> Supplier:
        if "image" in validated_data and instance.image:
            instance.image.delete(save=False)

        return super().update(instance, validated_data)
