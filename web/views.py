
# web/views.py

import json

from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import login_required

from nova_ai.modules.response.llm_response_generator import LLMResponse
from nova_ai.repositories import ConversationHRepository
from nova_ai.models import ConversationHistory


def home(request):
    recent_conversations = []

    if request.user.is_authenticated:
        recent_conversations = (
            ConversationHistory.objects
            .filter(user=request.user)
            .order_by("-updated_at")[:5]
        )

    return render(request, "home.html", {
        "recent_conversations": recent_conversations,
    })


@login_required
def chat_view(request, conversation_uuid=None):

    repository = ConversationHRepository(request.user)

    conversations = repository.get_conversations()

    active_conversation = None
    messages = []

    if conversation_uuid:
        active_conversation = get_object_or_404(
            ConversationHistory,
            conversation_uuid=conversation_uuid,
            user=request.user
        )

        messages = repository.get_messages(active_conversation)

    context = {
        "user": request.user,
        "conversations": conversations,
        "active_conversation": active_conversation,
        "messages": messages
    }

    return render(request, "chat.html", context)


@login_required
@require_POST
@csrf_protect
def submit_message(request):

    try:
        data = json.loads(request.body)

        user_message = data.get("message", "").strip()
        conversation_uuid = data.get("conversation_uuid")

        if not user_message:
            return JsonResponse(
                {"error": "Message cannot be empty."},
                status=400
            )

        repository = ConversationHRepository(request.user)

        # Resolve conversation.
        if conversation_uuid:

            conversation = get_object_or_404(
                ConversationHistory,
                conversation_uuid=conversation_uuid,
                user=request.user
            )

        else:
            conversation = repository.create_conversation(
                title=user_message[:150]
            )

        # Persist user message.
        repository.create_message(
            conversation,
            "user",
            user_message
        )

        # Retrieve the complete conversation history.
        history = repository.get_messages(conversation)

        llm_history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in history
        ]

        # Generate response using Nova's LLM.
        nova = LLMResponse()

        response = nova.generate(
            messages=llm_history
        )

        if not isinstance(response, str) or not response.strip():
            raise ValueError("Nova returned an empty response.")

        # Persist assistant response.
        repository.create_message(
            conversation,
            "assistant",
            response
        )

        return JsonResponse({
            "response": response,
            "conversation_uuid": str(
                conversation.conversation_uuid
            )
        })

    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON request."},
            status=400
        )

    except Exception as exc:
        return JsonResponse({
            "error": "Nova encountered an error: {}".format(exc)
        }, status=500)
