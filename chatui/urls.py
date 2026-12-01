from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_page, name="chat"),
    path("send/", views.send_message, name="send_message"),
    path("upload/", views.upload_documents, name="upload_documents"),
    path("ingest/", views.ingest_documents, name="ingest_documents"),
    path("clear/", views.clear_chat, name="clear_chat"),
]
