# Запустить сервер и клиент в Podman

## Начните с Git

В каталоге проекта проверьте состояние Git.

```bash
git status
```

```bash
git log --oneline
```

Возьмите рабочий коммит игры, прошедший тесты. Проверьте, что рабочая база на хосте лежит в `data/db.sqlite3`.

## Цель и критерии

**Вход.** Рабочий результат шага «[Настроить Ruff и сделать скилл ревью](16-review-skill.md)».

**История.** [US-11 из бэклога](03-sdlc-sdd.md#бэклог-user-stories).

**Результат.** Клиент обращается к Django по сети Podman. После пересоздания сервера игрок продолжает с сохранённой сцены, а база остаётся на хосте.

## Сделайте вручную

Откройте файлы из правой колонки и перенесите содержимое целиком по путям слева. Пути указаны от корня вашего проекта.

| Путь в вашем проекте | Полное содержимое файла |
| --- | --- |
| `config/settings.py` | [Открыть settings.py](../materials/17/config/settings.py) |
| `game.py` | [Открыть game.py](../materials/17/game.py) |
| `.containerignore` | [Открыть .containerignore](../materials/17/.containerignore) |
| `Dockerfile.server` | [Открыть Dockerfile.server](../materials/17/Dockerfile.server) |
| `Dockerfile.client` | [Открыть Dockerfile.client](../materials/17/Dockerfile.client) |

- Образ содержит файлы и инструкции для запуска. Контейнер — запущенный экземпляр образа. Bind mount даёт контейнеру доступ к реальному каталогу на хосте.
- Проверьте Podman.

  ```bash
  podman info
  ```

  На macOS и Windows Podman запускает Linux-контейнеры в виртуальной машине. Если её ещё нет, создайте её.

  ```bash
  podman machine init
  ```

  Запустите виртуальную машину, если она остановлена.

  ```bash
  podman machine start
  ```

  Команды ниже рассчитаны на Bash и Zsh. Виртуальной машине должен быть доступен каталог проекта. На macOS держите проект в домашнем каталоге, который Podman Machine обычно подключает по умолчанию.
- Сравните новые файлы с предыдущими. Значения переменных среды читает `os.environ.get` из модуля `os`.

  - `QUEST_DB_PATH` задаёт путь к базе. Без неё Django использует `data/db.sqlite3` в каталоге проекта.
  - `ALLOWED_HOSTS` теперь включает `quest-server`, чтобы Django принимал запросы из сети Podman.
  - `QUEST_API_URL` задаёт адрес Django для клиента. По умолчанию используется прежний локальный адрес.
- Создайте два Dockerfile в корне по таблице. Инструкции Dockerfile:

  - `FROM` задаёт базовый образ.
  - `WORKDIR` задаёт рабочий каталог внутри образа.
  - `COPY` копирует файлы проекта.
  - `RUN` выполняет команду при сборке.
  - `CMD` задаёт команду при запуске.

  Сервер берёт версию Django из `requirements.txt`. Флаг `-r` читает зависимости из файла, а `--no-cache-dir` отключает кэш pip внутри образа.

`Dockerfile.server`

```dockerfile
FROM docker.io/library/python:3.14.7-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY manage.py .
COPY config/ config/
COPY quest/ quest/
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]
```

`Dockerfile.client`

```dockerfile
FROM docker.io/library/python:3.14.7-slim
WORKDIR /app
COPY game.py .
CMD ["python", "game.py"]
```

- Адрес `0.0.0.0` позволяет Django принимать запросы через сетевой интерфейс контейнера. Флаг `--noreload` выключает перезапуск при правке исходников. Для контекста сборки исключите `data/`, `.git/`, `.venv/`, `.env`, `**/__pycache__/` и `*.sqlite3` через `.containerignore`.
- Соберите образы и создайте сеть.

  - `build` выполняет инструкции из Dockerfile. Флаг `-f` выбирает файл, `-t` задаёт имя образа, а точка обозначает каталог контекста.
  - `network create` создаёт сеть, где сервер будет доступен по имени контейнера.

```bash
podman build -f Dockerfile.server -t quest-server .
```

```bash
podman build -f Dockerfile.client -t quest-client .
```

```bash
podman network create quest-net
```

```bash
mkdir -p data
```

- Если Django уже работает на порту 8000, остановите его. Примените миграции к базе на хосте.

  - `run` создаёт контейнер.
  - `--rm` удаляет контейнер после выполнения команды.
  - `-v` подключает каталог в формате «хост:контейнер».
  - `-e` задаёт переменную среды.
  - `$PWD` подставляет абсолютный путь текущего каталога. Кавычки сохраняют пробелы в пути.

  SQLite может создавать рядом служебные файлы, поэтому подключается целый каталог. Для Linux с SELinux при необходимости добавьте суффикс `:Z` к подключению выделенного учебного каталога.

```bash
podman run --rm -v "$PWD/data:/data" -e QUEST_DB_PATH=/data/db.sqlite3 quest-server python manage.py migrate
```

- Для новой базы выполните команду ниже и ожидайте `Installed 9 object(s) from 1 fixture(s)`. С базой из предыдущих шагов переходите прямо к запуску.

```bash
podman run --rm -v "$PWD/data:/data" -e QUEST_DB_PATH=/data/db.sqlite3 quest-server python manage.py loaddata quest
```

- Запустите сервер и клиент.

  - `-d` оставляет сервер в фоне.
  - `--name` задаёт имя контейнера.
  - `--network` подключает контейнер к общей сети.
  - `-p` сопоставляет адрес и порт хоста с портом контейнера.
  - `-it` оставляет клиенту ввод и терминал для игры.

```bash
podman run -d --name quest-server --network quest-net -p 127.0.0.1:8000:8000 -v "$PWD/data:/data" -e QUEST_DB_PATH=/data/db.sqlite3 quest-server
```

```bash
podman run --rm -it --network quest-net -e QUEST_API_URL=http://quest-server:8000 quest-client
```

## Как делегировать часть работы

> В Plan предложи два Dockerfile для текущих `manage.py` и `game.py`. Проверь, какие файлы и зависимости нужны каждому образу. Сохрани базу в `data/db.sqlite3` на хосте через bind mount и предложи команды проверки без Compose. После согласования внеси только контейнерные файлы и настройки адреса клиента и пути базы.

## Проверьте, покажите и сохраните

1. С хоста прочитайте идентификатор стартовой сцены.

   ```bash
   curl -sS http://127.0.0.1:8000/api/v1/preview/ | jq .scene.id
   ```

   Ожидайте `"start"`.
2. Для US-11 войдите в клиент под новым именем `Мира-17`, сохраните выданный код и введите `1`, затем `0`. На хосте откройте базу.

   ```bash
   sqlite3 data/db.sqlite3
   ```

   Проверьте сохранённую сцену игрока.

   ```sql
   SELECT name, current_scene_id FROM quest_player WHERE name = 'Мира-17';
   ```

   Ожидайте `Мира-17|tower` и закройте SQLite.

   ```text
   .quit
   ```
3. Остановите сервер.

   ```bash
   podman stop quest-server
   ```

   Удалите остановленный контейнер.

   ```bash
   podman rm quest-server
   ```

   Повторите команду запуска сервера, затем клиента. Введите имя `Мира-17` и сохранённый код. Ожидайте `Вы поднялись к сигнальному огню.`.
4. Выполните на хосте тесты, линтинг и проверку форматирования.

   ```bash
   python manage.py test
   ```

   ```bash
   ruff check .
   ```

   ```bash
   ruff format --check .
   ```

   Сохраните Dockerfile, `.containerignore` и настройки в Git. Отметьте US-11 после проверки сохранённой сцены. При необходимости соберите [контрольную точку 17](../materials/checkpoints.md).

## Самопроверка

1. Почему после пересоздания контейнера игрок продолжает с прежней сцены?


<details>
<summary>Показать ответ</summary>

Сервер открывает тот же файл на хосте через подключённый каталог.

</details>

## Полезные материалы

- Dockerfile, контекст и аргументы сборки. [Сборка образов Podman](https://docs.podman.io/en/latest/markdown/podman-build.1.html)
- Публикация портов и подключение каталога. [Запуск контейнера и bind mount](https://docs.podman.io/en/latest/markdown/podman-run.1.html)
- Создание сети и разрешение имён. [Сеть Podman](https://docs.podman.io/en/latest/markdown/podman-network-create.1.html)
- Подготовка машины на macOS и Windows. [Podman Machine](https://docs.podman.io/en/latest/markdown/podman-machine.1.html)
- Установка Podman для своего компьютера. [Инструкция установки](https://podman.io/docs/installation)

Дальше → [Оглавление курса](../README.md).
