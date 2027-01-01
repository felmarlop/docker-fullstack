from rest_framework import serializers

from app.commerce.models import Stock


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = (
            "id",
            "product",
            "supplier",
            "quantity",
            "created_at",
            "updated_at",
        )
