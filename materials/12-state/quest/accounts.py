import secrets
from hashlib import sha256

from django.contrib.auth.hashers import check_password, make_password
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


def invalid_credentials():
    return error(403, "invalid_credentials", "Проверьте имя и код доступа.")


@api_method("POST")
def resume(request):
    data, failure = read_object(request)
    if failure is not None:
        return failure
    name = cleaned_name(data.get("name"))
    code = data.get("access_code")
    if name is None or not isinstance(code, str):
        return invalid_request()
    if len(code) != 8 or not code.isascii() or not code.isdecimal():
        return invalid_request()

    player = Player.objects.filter(name=name).first()
    if player is None or not check_password(code, player.access_code_hash):
        return invalid_credentials()

    token = secrets.token_urlsafe(32)
    Player.objects.filter(pk=player.pk).update(active_token_hash=token_hash(token))
    player.refresh_from_db()
    return JsonResponse({"token": token, "scene": scene_data(player.current_scene)})


def active_player(request):
    parts = request.headers.get("Authorization", "").split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    return (
        Player.objects.select_related("current_scene")
        .filter(active_token_hash=token_hash(parts[1]))
        .first()
    )


def invalid_token():
    return error(
        401, "invalid_token", "Предъявите действующий токен.", {"WWW-Authenticate": "Bearer"}
    )


@api_method("GET")
def game_state(request):
    player = active_player(request)
    if player is None:
        return invalid_token()
    return JsonResponse({"scene": scene_data(player.current_scene)})
