# web/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("chat/", views.chat_view, name="chat"),

    path(
        "chat/submit/",
        views.submit_message,
        name="submit_message"
    ),

    path(
        "chat/<uuid:conversation_uuid>/",
        views.chat_view,
        name="conversation"
    ),
]