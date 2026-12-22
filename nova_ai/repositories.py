
# nova_ai/repositories.py

from django.utils import timezone

from .models import ConversationHistory, Message


class ConversationHRepository:

    def __init__(self, user):
        self.user = user

    def create_conversation(self, title="New Chat"):
        return ConversationHistory.objects.create(
            user=self.user,
            title=title
        )

    def create_message(self, conversation, role, content):

        if conversation.user_id != self.user.pk:
            raise PermissionError(
                "You lack access to this conversation."
            )

        try:
            role = Message.Role(role)
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"{role} is not a recognised role!"
            ) from exc

        content = content.strip()

        if not content:
            raise ValueError("Message content cannot be empty.")

        message = Message.objects.create(
            conversation=conversation,
            role=role.value,
            content=content
        )

        ConversationHistory.objects.filter(
            pk=conversation.pk
        ).update(updated_at=timezone.now())

        return message

    def get_messages(self, conversation):

        if conversation.user_id != self.user.pk:
            raise PermissionError(
                "You lack access to this conversation."
            )

        return conversation.messages.all()

    def get_conversations(self):
        return self.user.conversations.all()
