from django.urls import path

from .accounts import register, resume
from .views import preview

urlpatterns = [
    path("preview/", preview),
    path("players/", register),
    path("sessions/", resume),
]
