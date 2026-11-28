import json
from urllib.request import urlopen


def show_scene(scene):
    print(scene["text"])
    if scene["finished"]:
        return
    if scene["ascii_image"] is not None:
        print(scene["ascii_image"])
    for action in scene["actions"]:
        print(f"{action['number']}. {action['label']}")


with urlopen("http://127.0.0.1:8000/api/v1/preview/", timeout=5) as response:
    data = json.load(response)
show_scene(data["scene"])
