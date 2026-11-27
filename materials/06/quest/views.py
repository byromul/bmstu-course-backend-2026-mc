from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def preview(request):
    if request.method != "GET":
        return JsonResponse(
            {"code": "method_not_allowed", "message": "Используйте GET."},
            status=405,
            headers={"Allow": "GET"},
        )
    return JsonResponse(
        {
            "scene": {
                "id": "start",
                "text": "Вы у входа.",
                "ascii_image": None,
                "actions": [],
                "finished": True,
            },
        }
    )
