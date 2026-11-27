from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Scene
from .scenes import scene_data


@csrf_exempt
def preview(request):
    if request.method != "GET":
        return JsonResponse(
            {"code": "method_not_allowed", "message": "Используйте GET."},
            status=405,
            headers={"Allow": "GET"},
        )
    start = Scene.objects.filter(pk="start").first()
    if start is None:
        return JsonResponse(
            {"code": "scenario_unavailable", "message": "Сценарий пока недоступен."},
            status=503,
        )
    return JsonResponse({"scene": scene_data(start)})
