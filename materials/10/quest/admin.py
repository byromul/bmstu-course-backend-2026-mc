from django.contrib import admin

from .models import AsciiImage, Scene, Transition

admin.site.register(Scene)
admin.site.register(Transition)
admin.site.register(AsciiImage)
