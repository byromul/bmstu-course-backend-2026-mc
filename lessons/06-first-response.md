# Получить JSON и разобрать его с curl и jq

## Начните с Git

Из второго окна в каталоге проекта выполните `git status`. Сверьте, что Django запускается и контракт просмотра есть.

## Цель и критерии

**Вход.** Рабочий результат шага «[Создать проект и приложение Django](05-django-project.md)».

**История.** [US-01 из бэклога](03-sdlc-sdd.md#бэклог-user-stories).

**Результат.** `GET /api/v1/preview/` возвращает `200` и пробную сцену. Если отправить `POST`, ожидаем `405`, заголовок `Allow: GET` и JSON-ошибку.

## Сделайте вручную

1. В `config/urls.py` импортируйте `include` из `django.urls` рядом с `path`. В список `urlpatterns` добавьте `path("api/v1/", include("quest.urls"))`. `include` передаёт оставшуюся часть адреса таблице приложения.
2. Создайте `quest/urls.py`. Пустой список адресов не найдёт ни одной страницы. Здесь `path` связывает `preview/` с функцией `preview`.

   ```python
   from django.urls import path

   from .views import preview

   urlpatterns = [path("preview/", preview)]
   ```

3. В `quest/views.py` добавьте функцию. `request.method` содержит метод HTTP, а `JsonResponse` преобразует словарь в JSON. Именованные аргументы `status` и `headers` задают код состояния и заголовки. `None` и `True` в Python становятся `null` и `true` в JSON. Декоратор `@csrf_exempt` отключает браузерную проверку подлинности запроса CSRF только для этого обработчика. Так он сам отвечает `405` на неподдерживаемый метод. Админка продолжает использовать встроенную защиту.

   ```python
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

       return JsonResponse({
           "scene": {
               "id": "start",
               "text": "Вы у входа.",
               "ascii_image": None,
               "actions": [],
               "finished": True,
           },
       })
   ```

## Как делегировать часть работы

> Прочитай `AGENTS.md`, US-01 в `spec.md` и операцию просмотра в `openapi.yaml`. В Plan предложи правку только для `config/urls.py`, `quest/urls.py` и `quest/views.py`. Покажи, как проверить `200` для GET и JSON с `405` и `Allow: GET` для POST. Дождись моего согласия. В Build внеси согласованную правку и покажи изменённые файлы.

## Проверьте, покажите и сохраните

1. При работающем Django выполните во втором окне первый запрос. `curl` принимает адрес и по умолчанию делает `GET`.

   ```bash
   curl http://127.0.0.1:8000/api/v1/preview/
   ```

2. Символ `|` передаёт вывод команды слева на вход команды справа. `jq .` печатает весь отформатированный JSON, а `jq .scene.text` выбирает поле `text` внутри `scene`. Ожидаемый результат второй команды — `"Вы у входа."`.

   ```bash
   curl http://127.0.0.1:8000/api/v1/preview/ | jq .
   curl http://127.0.0.1:8000/api/v1/preview/ | jq .scene.text
   ```

3. Для проверки кода и заголовков используйте `curl -i` с тем же адресом. `-i` показывает заголовки перед телом. Затем добавьте `-X POST`, где `-X` задаёт метод. Сверьте статус `405`, заголовок `Allow: GET` и поле `code` верхнего уровня со значением `method_not_allowed`.
4. Проверьте `git diff`. Новый файл откройте отдельно или посмотрите после `git add` через `git diff --cached`. Покажите ответ и строку запроса в журнале Django, сохраните коммит и обновите статус задачи.

Если проверка POST вернула HTML со статусом `403`, можно попросить агента разобрать симптом:

> `curl -i -X POST http://127.0.0.1:8000/api/v1/preview/` вернул HTML со статусом 403. По контракту ожидаю JSON со статусом 405 и `Allow: GET`. Проверь, что запрос дошёл до нужного обработчика, и предложи способ подтвердить причину.

## Самопроверка

1. Как проверить Django отдельно от клиента на Python?


<details>
<summary>Показать ответ</summary>

Запросить тот же адрес командой `curl`.

</details>

## Полезные материалы

- Связь адреса и обработчика. [Маршруты Django](https://docs.djangoproject.com/en/5.2/topics/http/urls/)
- Преобразование словаря в JSON-ответ. [JsonResponse](https://docs.djangoproject.com/en/5.2/ref/request-response/#jsonresponse-objects)
- Флаги `-i` и `-X`. [Руководство curl](https://curl.se/docs/manpage.html)
- Фильтр `.` и доступ к полям. [Руководство jq](https://jqlang.org/manual/)

Дальше → [Показать пробную сцену в консоли](07-preview-client.md).
