import json
from functools import wraps

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


def error(status, code, message, headers=None):
    return JsonResponse({"code": code, "message": message}, status=status, headers=headers)


def api_method(method):
    def decorate(view):
        @csrf_exempt
        @wraps(view)
        def wrapped(request):
            if request.method != method:
                return error(405, "method_not_allowed", f"Используйте {method}.", {"Allow": method})
            return view(request)

        return wrapped

    return decorate


def invalid_request():
    return error(400, "invalid_request", "Проверьте поля запроса.")


def read_object(request):
    if request.content_type != "application/json":
        return None, error(
            415, "unsupported_media_type", "Передайте Content-Type application/json."
        )
    try:
        data = json.loads(request.body.decode("utf-8"))
    except UnicodeDecodeError, ValueError, RecursionError:
        return None, invalid_request()
    if not isinstance(data, dict):
        return None, invalid_request()
    return data, None
