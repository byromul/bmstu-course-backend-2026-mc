import secrets
from hashlib import sha256

from django.contrib.auth.hashers import make_password
from django.http import JsonResponse

from .http import api_method, error, invalid_request, read_object
from .models import Player, Scene
from .scenes import scene_data


def cleaned_name(value):
    if not isinstance(value, str):
        return None
    name = value.strip()
    if not 1 <= len(name) <= 40 or name == "0":
        return None
    return name


def token_hash(token):
    return sha256(token.encode("utf-8")).hexdigest()


def name_taken():
    return error(409, "name_taken", "Введите код доступа.")


@api_method("POST")
def register(request):
    data, failure = read_object(request)
    if failure is not None:
        return failure
    name = cleaned_name(data.get("name"))
    if name is None:
        return invalid_request()
    if Player.objects.filter(name=name).exists():
        return name_taken()
    start = Scene.objects.filter(pk="start").first()
    if start is None:
        return error(503, "scenario_unavailable", "Сценарий пока недоступен.")

    access_code = f"{secrets.randbelow(10**8):08d}"
    token = secrets.token_urlsafe(32)
    _, created = Player.objects.get_or_create(
        name=name,
        defaults={
            "current_scene": start,
            "access_code_hash": make_password(access_code, hasher="pbkdf2_sha1"),
            "active_token_hash": token_hash(token),
        },
    )
    if not created:
        return name_taken()
    return JsonResponse(
        {"access_code": access_code, "token": token, "scene": scene_data(start)},
        status=201,
    )
