from django.urls import path

from .accounts import game_state, register, resume
from .views import preview

urlpatterns = [
    path("preview/", preview),
    path("players/", register),
    path("sessions/", resume),
    path("game/", game_state),
]
