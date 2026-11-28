from django.urls import path

from .accounts import register
from .views import preview

urlpatterns = [
    path("preview/", preview),
    path("players/", register),
]
