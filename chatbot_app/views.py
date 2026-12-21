from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

import bot

from .models import bot_reply, chat


class chat_view(ListView):
    model = chat
    template_name = "chat_bot/index.html"
    context_object_name = "chat_data"


class send_chatdata(View):
    """Accept a chat message and return the bot response as JSON."""

    def post(self, request):
        message = (request.POST.get("chat_msg") or "").strip()
        login_user = (request.POST.get("login_user") or "user1").strip()

        if not message:
            return JsonResponse({"error": "Please enter a message."}, status=400)
        if len(message) > 1000:
            return JsonResponse(
                {"error": "Messages must be 1000 characters or fewer."},
                status=400,
            )
        if not login_user:
            return JsonResponse({"error": "A chat user is required."}, status=400)
        if len(login_user) > 100:
            return JsonResponse({"error": "Invalid chat user."}, status=400)

        reply = bot.chat(message)
        matching_replies = bot_reply.objects.filter(
            Q(keyword1__icontains=message)
            | Q(keyword2__icontains=message)
            | Q(keyword3__icontains=message)
        )
        for saved_reply in matching_replies:
            if saved_reply.answer:
                reply = saved_reply.answer
                break

        timestamp = timezone.localtime().strftime("%H:%M")
        chat.objects.create(
            message=reply,
            sender="bot",
            chat_owner=login_user,
            time=timestamp,
        )
        user_message = chat.objects.create(
            message=message,
            sender="user",
            chat_owner=login_user,
            time=timestamp,
        )

        return JsonResponse({
            "chat_data": {
                "id": user_message.id,
                "chat_msg": user_message.message,
                "message_sender": user_message.sender,
                "login_user": user_message.chat_owner,
                "chat_time": user_message.time,
                "bot_reply1": reply,
            }
        })
