# nova_ai/admin.py

from django.contrib import admin
from .models import (
    NovaProfile,
    ConversationHistory,
    Message
)


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(ConversationHistory)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user",
        "created_at",
        "updated_at"
    )

    search_fields = ("title", "user__username")

    inlines = [MessageInline]


admin.site.register(NovaProfile)