from django.contrib import admin

from app.subscription.models import Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    """
    Administration interface for the subscriptions.
    """

    list_display = (
        "id",
        "name",
        "plan",
        "status",
        "stripe_customer__user__username",
        "current_period_start",
        "current_period_end",
    )
    list_filter = ("status", "plan")
    search_fields = (
        "name",
        "plan",
        "stripe_customer__user__email",
        "stripe_customer__user__username",
    )
    ordering = ("-created_at",)
