from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from app.authentication.models.social import SocialAccount
from app.authentication.models.user import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Administration interface for the custom user model.
    """

    pass


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "provider")
    list_filter = ("provider",)
    search_fields = ("user__username", "provider")
    readonly_fields = ("user", "provider")
    ordering = ("-provider",)
