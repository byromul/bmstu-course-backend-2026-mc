import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

API_URL = "http://127.0.0.1:8000"


class ApiError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class ConnectionProblem(Exception):
    pass


def api_request(path, data=None, token=None):
    headers = {}
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode("utf-8")
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(API_URL + "/api/v1/" + path, data=body, headers=headers)
    try:
        with urlopen(request, timeout=5) as response:
            return json.load(response)
    except HTTPError as response:
        with response:
            try:
                error = json.load(response)
                raise ApiError(error["code"], error["message"]) from None
            except ValueError, KeyError, TypeError, OSError:
                raise ConnectionProblem("Сервер вернул неожиданный ответ.") from None
    except OSError, ValueError:
        raise ConnectionProblem("Не удалось получить ответ сервера.") from None


def show_scene(scene):
    print(scene["text"])
    if scene["finished"]:
        return
    if scene["ascii_image"] is not None:
        print(scene["ascii_image"])
    for action in scene["actions"]:
        print(f"{action['number']}. {action['label']}")


def sign_in():
    while True:
        name = input("Как вас зовут? ").strip()
        if name == "0":
            return None
        try:
            joined = api_request("players/", {"name": name})
        except ApiError as error:
            if error.code == "name_taken":
                return resume(name)
            if error.code != "invalid_request":
                raise
            print(error)
        else:
            print(f"Код доступа: {joined['access_code']}")
            return joined


def resume(name):
    while True:
        code = input("Введите код доступа: ").strip()
        if code == "0":
            return None
        try:
            return api_request("sessions/", {"name": name, "access_code": code})
        except ApiError as error:
            if error.code != "invalid_credentials":
                raise
            print(error)


def main():
    try:
        joined = sign_in()
        if joined is not None:
            show_scene(joined["scene"])
    except (ApiError, ConnectionProblem) as error:
        print(error)
    except EOFError, KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
