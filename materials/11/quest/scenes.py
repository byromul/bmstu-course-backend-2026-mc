from .models import AsciiImage


def scene_payload(scene_id, text, image, actions):
    ordered = sorted(actions, key=lambda action: action["number"])
    return {
        "id": scene_id,
        "text": text,
        "ascii_image": image,
        "actions": ordered,
        "finished": not ordered,
    }


def scene_data(scene):
    image = AsciiImage.objects.filter(scene=scene).values_list("text", flat=True).first()
    actions = list(scene.outgoing.values("number", "label"))
    return scene_payload(scene.pk, scene.text, image, actions)
