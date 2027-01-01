from __future__ import annotations

from pathlib import Path

from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone
from phonenumber_field.modelfields import PhoneNumberField

from app.authentication import validators
from app.subscription.models import Subscription
from app.subscription.models.choices import SubscriptionStatus


def avatar_upload_to(instance: User, filename: str) -> str:
    if instance.pk is None:
        raise ValueError("User must be created before uploading an avatar.")

    extension = Path(filename).suffix.lower()
    date = timezone.localdate().strftime("%Y%m%d")
    return f"avatars/user-{instance.pk}-{date}{extension}"


class User(AbstractUser):
    """
    Custom user model.
    """

    pending_email = models.EmailField(
        blank=True,
        null=True,
        unique=True,
    )

    phone = PhoneNumberField(
        unique=True,
        null=True,
        blank=True,
        help_text="Phone number in E.164 format.",
    )

    is_phone_verified = models.BooleanField(default=False)

    avatar = models.ImageField(
        upload_to=avatar_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
            ),
            validators.validate_avatar_size,
        ],
    )

    def has_active_subscription(self) -> bool:
        return Subscription.objects.filter(
            stripe_customer__user_id=self.pk,
            status=SubscriptionStatus.ACTIVE,
        ).exists()
