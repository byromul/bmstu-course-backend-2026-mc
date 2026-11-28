from django.http import JsonResponse

from .accounts import active_player, invalid_token
from .http import api_method, error, invalid_request, read_object
from .models import Player, Transition
from .scenes import scene_data


def stale_scene():
    return error(409, "stale_scene", "Получите текущую сцену.")


@api_method("POST")
def choose_action(request):
    player = active_player(request)
    if player is None:
        return invalid_token()

    data, failure = read_object(request)
    if failure is not None:
        return failure
    scene_id, number = data.get("scene_id"), data.get("number")
    if not isinstance(scene_id, str) or not scene_id or type(number) is not int or number < 1:
        return invalid_request()
    if scene_id != player.current_scene_id:
        return stale_scene()

    transition = (
        Transition.objects.select_related("target")
        .filter(source_id=scene_id, number=number)
        .first()
    )
    if transition is None:
        return error(400, "invalid_action", "Выберите доступное действие.")

    updated = Player.objects.filter(
        pk=player.pk, current_scene_id=scene_id, active_token_hash=player.active_token_hash
    ).update(current_scene=transition.target)
    if not updated:
        if active_player(request) is None:
            return invalid_token()
        return stale_scene()

    return JsonResponse({"scene": scene_data(transition.target)})
