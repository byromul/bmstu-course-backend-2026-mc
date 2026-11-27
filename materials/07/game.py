import json
from urllib.request import urlopen


with urlopen("http://127.0.0.1:8000/api/v1/preview/", timeout=5) as response:
    data = json.load(response)
print(data["scene"]["text"])
