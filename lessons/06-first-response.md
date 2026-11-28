# Получить JSON и разобрать его с curl и jq

## Начните с Git

Во втором окне в каталоге проекта проверьте состояние Git.

```bash
git status
```

Сверьте, что Django запускается и контракт просмотра есть.

## Цель и критерии

**Вход.** Рабочий результат шага «[Создать проект и приложение Django](05-django-project.md)».

**История.** [US-01 из бэклога](03-sdlc-sdd.md#бэклог-user-stories).

**Результат.** `GET /api/v1/preview/` возвращает `200` и пробную сцену. Если отправить `POST`, ожидаем `405`, заголовок `Allow: GET` и JSON-ошибку.

## Сделайте вручную

Откройте файлы из правой колонки и перенесите содержимое целиком по путям слева. Пути указаны от корня вашего проекта.

| Путь в вашем проекте | Полное содержимое файла |
| --- | --- |
| `config/urls.py` | [Открыть urls.py](../materials/06/config/urls.py) |
| `quest/urls.py` | [Открыть urls.py](../materials/06/quest/urls.py) |
| `quest/views.py` | [Открыть views.py](../materials/06/quest/views.py) |
| `quest/tests.py` | [Открыть tests.py](../materials/06/quest/tests.py) |

1. В `config/urls.py` найдите строку ниже. `include` передаёт оставшуюся часть адреса таблице приложения.

   ```python
   path("api/v1/", include("quest.urls")),
   ```
2. Создайте `quest/urls.py`. Пустой список адресов не найдёт ни одной страницы. Здесь `path` связывает `preview/` с функцией `preview`.

   ```python
   from django.urls import path

   from .views import preview

   urlpatterns = [path("preview/", preview)]
   ```

3. В `quest/views.py` найдите функцию `preview`.

   - `request.method` содержит метод HTTP.
   - `JsonResponse` преобразует словарь в JSON. Аргументы `status` и `headers` задают код состояния и заголовки.
   - Значения Python `None` и `True` становятся `null` и `true` в JSON.
   - Декоратор `@csrf_exempt` отключает проверку CSRF только для этого обработчика. Он сам отвечает `405` на неподдерживаемый метод. Админка продолжает использовать встроенную защиту.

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

4. В `quest/tests.py` найдите два автоматических теста.

   - `self.client.get` и `self.client.post` отправляют запросы через Django из теста.
   - `assertEqual` сравнивает результат с ожиданием.
   - `SimpleTestCase` подходит, потому что пробная сцена ещё не использует базу.

## Как делегировать часть работы

> Прочитай `AGENTS.md`, US-01 в `spec.md` и операцию просмотра в `openapi.yaml`. В Plan предложи правку только для `config/urls.py`, `quest/urls.py` и `quest/views.py`. Покажи, как проверить `200` для GET и JSON с `405` и `Allow: GET` для POST. Дождись моего согласия. В Build внеси согласованную правку и покажи изменённые файлы.

## Проверьте, покажите и сохраните

1. При работающем Django выполните во втором окне первый запрос. `curl` принимает адрес и по умолчанию делает `GET`.

   ```bash
   curl http://127.0.0.1:8000/api/v1/preview/
   ```

2. Передайте JSON из `curl` в `jq`.

   - Символ `|` передаёт вывод команды слева на вход команды справа.
   - Фильтр `.` печатает весь отформатированный JSON.
   - Фильтр `.scene.text` выбирает поле `text` внутри `scene`. Ожидаемый результат — `"Вы у входа."`.

   ```bash
   curl http://127.0.0.1:8000/api/v1/preview/ | jq .
   ```

   ```bash
   curl http://127.0.0.1:8000/api/v1/preview/ | jq .scene.text
   ```

3. Для проверки кода и заголовков добавьте флаг `-i`. Он показывает заголовки перед телом.

   ```bash
   curl -i http://127.0.0.1:8000/api/v1/preview/
   ```

   Флаг `-X` выбирает метод. Отправьте запрос методом POST.

   ```bash
   curl -i -X POST http://127.0.0.1:8000/api/v1/preview/
   ```

   Сверьте статус `405`, заголовок `Allow: GET` и поле `code` со значением `method_not_allowed`.
4. Во втором окне запустите автоматические тесты командой Django.

   ```bash
   python manage.py test
   ```

   Ожидайте `Ran 2 tests` и `OK`. Это проверка двух критериев US-01.
5. Посмотрите изменения в отслеживаемых файлах.

   ```bash
   git diff
   ```

   Добавьте новый файл `quest/urls.py` в набор для коммита.

   ```bash
   git add quest/urls.py
   ```

   Проверьте подготовленный набор. Покажите ответ и строку запроса в журнале Django, сохраните коммит и обновите статус задачи.

   ```bash
   git diff --cached
   ```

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
