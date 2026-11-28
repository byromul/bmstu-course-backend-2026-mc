import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

API_URL = os.environ.get("QUEST_API_URL", "http://127.0.0.1:8000").rstrip("/")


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


def recover_state(token, message):
    print(message)
    while True:
        choice = input("Получить текущую сцену: 1. Выйти: 0. ").strip()
        if choice == "0":
            return None
        if choice == "1":
            return api_request("game/", token=token)["scene"]
        print("Введите 1 или 0.")


def play(scene, token):
    while scene is not None:
        show_scene(scene)
        if scene["finished"]:
            return
        raw = input("Номер действия, 0 для выхода: ").strip()
        if raw == "0":
            return

        try:
            number = int(raw)
        except ValueError:
            print("Введите номер действия.")
            continue
        if number < 1:
            print("Введите положительный номер действия.")
            continue

        try:
            result = api_request(
                "game/actions/", {"scene_id": scene["id"], "number": number}, token
            )
            scene = result["scene"]
        except ApiError as error:
            if error.code == "stale_scene":
                scene = recover_state(token, "Сцена изменилась.")
            elif error.code == "invalid_action":
                print(error)
            else:
                raise
        except ConnectionProblem:
            scene = recover_state(token, "Исход хода неизвестен.")


def main():
    try:
        joined = sign_in()
        if joined is not None:
            play(joined["scene"], joined["token"])
    except (ApiError, ConnectionProblem) as error:
        print(error)
    except EOFError, KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
