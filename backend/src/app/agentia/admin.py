from django.contrib import admin

from app.agentia.models import Conversation, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("role", "content", "created_at")
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "name", "messages", "created_at")
    search_fields = ("user__email", "name")
    ordering = ("-created_at",)
    inlines = (MessageInline,)

    @admin.display(description="Messages")
    def messages(self, obj: Conversation) -> int:
        return obj.messages.count()  # type: ignore


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation__user", "content", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("content", "conversation__user__email")
    readonly_fields = ("conversation", "role", "content", "created_at")
    ordering = ("-created_at",)
