from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import chat


class ChatEndpointTests(TestCase):
    def test_rejects_empty_message(self):
        response = self.client.post(
            reverse("send_c"),
            {"chat_msg": "   ", "login_user": "user1"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Please enter a message.")
        self.assertEqual(chat.objects.count(), 0)

    def test_rejects_message_over_limit(self):
        response = self.client.post(
            reverse("send_c"),
            {"chat_msg": "x" * 1001, "login_user": "user1"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(chat.objects.count(), 0)

    @patch("chatbot_app.views.bot.chat", return_value="Hello from MedBot")
    def test_returns_and_saves_chat_exchange(self, mocked_bot):
        response = self.client.post(
            reverse("send_c"),
            {"chat_msg": "Hello", "login_user": "user1"},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()["chat_data"]
        self.assertEqual(payload["chat_msg"], "Hello")
        self.assertEqual(payload["bot_reply1"], "Hello from MedBot")
        self.assertEqual(chat.objects.count(), 2)
        mocked_bot.assert_called_once_with("Hello")

    def test_get_is_not_allowed(self):
        response = self.client.get(reverse("send_c"))
        self.assertEqual(response.status_code, 405)
