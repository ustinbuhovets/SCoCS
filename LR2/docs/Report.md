# Лабораторная работа №2. Работа с Docker

**Выполнил:** Устин  
**Тема:** Работа с Docker  
**Цель:** Познакомиться с возможностями и получить практические навыки работы с Docker

---

## Этап 1. Установка Docker и базовые команды

### Проверка версии Docker и запуск hello-world

Проверка установленной версии Docker и запуск первого контейнера `hello-world`, который подтверждает корректность установки.

```bash
docker --version
docker run hello-world
```

![docker --version и hello-world](img/img01.png)

---

### Запуск контейнера docker/getting-started

Запуск обучающего контейнера `docker/getting-started` в фоновом режиме с пробросом порта 8080.

```bash
docker run -d -p 8080:80 docker/getting-started
```

![docker run getting-started](img/img02.png)

---

### Tutorial в браузере

Открытие обучающего руководства из контейнера `docker/getting-started` по адресу `http://localhost:8080`. Объясняются флаги команды: `-d` — фоновый режим, `-p 80:80` — проброс порта, `docker/getting-started` — используемый образ.

![Getting Started tutorial в браузере](img/img03.png)

---

### Команды docker ps, images, stop, start

Демонстрация основных команд жизненного цикла контейнера: просмотр запущенных контейнеров, список образов, остановка и повторный запуск.

```bash
docker ps
docker images
docker stop cb91bfc32b57
docker ps -a
docker start cb91bfc32b57
docker ps
```

![docker ps images stop start](img/img04.png)

---

### Команда docker logs

Просмотр логов контейнера `docker/getting-started` — видны логи nginx: конфигурация, запуск рабочих процессов и входящие HTTP-запросы.

```bash
docker logs cb91bfc32b57
```

![docker logs](img/img05.png)

---

### Команда docker inspect

Получение IP-адреса контейнера с помощью `docker inspect`. Контейнеру назначен адрес `172.17.0.2`.

```bash
docker inspect cb91bfc32b57 | grep -i ipaddress
```

![docker inspect](img/img06.png)

---

## Этап 2. Скрипт с использованием geometric_lib

### Клонирование репозитория geometric_lib

Создание рабочей директории `docker_geometric` и клонирование репозитория с геометрической библиотекой с GitHub. Репозиторий содержит файлы `circle.py`, `square.py` и папку `docs`.

```bash
mkdir docker_geometric
cd docker_geometric
git clone https://github.com/smartiqaorg/geometric_lib
ls
cd geometric_lib && ls
```

![git clone geometric_lib](img/img07.png)

---

### Скрипт app.py

Python-скрипт `app.py`, использующий функции из `geometric_lib`. Фигура и параметры передаются через переменные окружения `FIGURE` и `PARAM1`. Поддерживаются фигуры `circle` и `square`.

```bash
cat app.py
```

![cat app.py](img/img08.png)

---

### Структура директории (до добавления Dockerfile)

Проверка структуры проекта: файл `app.py` и директория `geometric_lib` с библиотекой.

```bash
tree
```

![tree структура без Dockerfile](img/img09.png)

---

### Dockerfile для geometric_app

Содержимое Dockerfile для сборки образа. Используется базовый образ `python:3.9-slim`, копируется библиотека `geometric_lib` и скрипт `app.py`, после чего устанавливаются права на выполнение.

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY geometric_lib /geometric_lib

COPY app.py .

RUN chmod +x app.py

CMD ["python", "app.py"]
```

![Dockerfile geometric](img/img10.png)

---

### Структура директории (после добавления Dockerfile)

После создания `Dockerfile` структура проекта теперь содержит 5 файлов: `app.py`, `Dockerfile` и директорию `geometric_lib`.

```bash
tree
```

![tree структура с Dockerfile](img/img11.png)

---

### Сборка образа docker build

Запуск сборки Docker-образа `geometric_app`. Выполнено 10 из 10 шагов: загрузка базового образа `python:3.9-slim`, установка рабочей директории, копирование файлов, сборка и экспорт образа.

```bash
docker build -t geometric_app .
```

![docker build geometric_app](img/img12.png)

---

### Запуск контейнера с передачей параметров через env

Тестирование контейнера с передачей данных через переменные окружения. Вычисляются площадь и периметр круга с радиусом 5 и квадрата со стороной 10.

```bash
docker run --rm -e FIGURE=circle -e PARAM1=5 geometric_app
docker run --rm -e FIGURE=square -e PARAM1=10 geometric_app
```

![docker run с переменными окружения](img/img13.png)

---

## Этап 3. Многоконтейнерное приложение: Go API + Prometheus + Grafana

### Клонирование проекта go-prometheus-monitoring

Создание рабочей директории `docker_golang_project` и клонирование проекта `dockersamples/go-prometheus-monitoring` с GitHub. Структура репозитория: `main.go`, `Dockerfile`, `compose.yaml`, папка `Docker/` с конфигами Prometheus и Grafana.

```bash
mkdir docker_golang_project
cd docker_golang_project
git clone https://github.com/dockersamples/go-prometheus-monitoring.git
tree
```

![git clone go-prometheus-monitoring](img/img14.png)

---

### Dockerfile проекта

Многоэтапный Dockerfile: на этапе `builder` используется `golang:1.24-alpine` с `CGO_ENABLED=0` для статической сборки бинарника `/app`. Финальный образ основан на `alpine:3.17` — копируется только собранный бинарник.

```bash
cat Dockerfile
```

![cat Dockerfile](img/img15.png)

---

### Сборка образов и запуск через Docker Compose

Запуск `docker compose up --build` — сборка Go-приложения (16/16 шагов) и загрузка образов Prometheus `v2.55.0` и Grafana `11.3.0`.

```bash
docker compose up --build
```

![docker compose up --build](img/img16.png)

---

### docker compose up -d (повторный запуск)

Повторный запуск в фоновом режиме — все три контейнера (`go-api`, `prometheus`, `grafana`) стартуют за 0.3 секунды из кэша.

```bash
docker compose up -d
docker ps
```

![docker compose up -d](img/img17.png)

---

### Остановка docker compose

Graceful-остановка всех сервисов через `Ctrl+C`. Все три контейнера корректно завершили работу: `go-api` exited with code 2, `prometheus` и `grafana` — с кодом 0.

![docker compose stop](img/img18.png)

---

### compose.yaml

Содержимое файла `compose.yaml`: три сервиса в общей сети `go-network`. Сервис `api` собирается из Dockerfile с healthcheck, `prometheus` монтирует конфиг `prometheus.yml`, `grafana` монтирует `datasource.yaml` и том `grafana-data`.

![compose.yaml](img/img19.png)

---

### docker compose ps

Проверка статуса запущенных контейнеров: `go-api` (порт 8000, unhealthy — healthcheck указывает на несуществующий `/health`), `grafana` (порт 3000), `prometheus` (порт 9090).

```bash
docker compose ps
```

![docker compose ps](img/img20.png)

---

### docker images и docker ps

Список всех образов: `go-api:latest` (35.4 МБ), `grafana/grafana:11.3.0` (646 МБ), `prom/prometheus:v2.55.0` (407 МБ). Все три контейнера запущены.

```bash
docker images
docker ps
```

![docker images и docker ps](img/img21.png)

---

### docker compose logs api

Логи сервиса `api` — Prometheus каждые 10 секунд опрашивает эндпоинт `/metrics` (статус 200, адрес `172.18.0.4`).

```bash
docker compose logs api --tail=30
```

![docker compose logs api](img/img22.png)

---

### Эндпоинт /metrics в браузере

Открытие `http://localhost:8000/metrics` в браузере — Go API экспортирует метрики в формате Prometheus. Видна метрика `api_http_request_error_total` с лейблами `path` и `status`.

![localhost:8000/metrics](img/img23.png)

---

### Prometheus в браузере

Открытие веб-интерфейса Prometheus по адресу `http://localhost:9090`. Интерфейс позволяет выполнять PromQL-запросы к собранным метрикам.

![Prometheus UI](img/img24.png)

---

### docker logs prometheus

Просмотр логов контейнера Prometheus. Видны: загрузка конфигурации из `prometheus.yml`, запуск TSDB, воспроизведение WAL-сегментов, запуск rule manager и готовность к приёму запросов на порту `9090`.

```bash
docker logs prometheus --tail 20
```

![docker logs prometheus](img/img25.png)

---

### docker inspect prometheus

Получение IP-адреса контейнера Prometheus через `docker inspect`. Адрес в сети `go-network` — `172.18.0.4`.

```bash
docker inspect prometheus | grep -i ipaddress
```

![docker inspect prometheus](img/img26.png)

---

### docker stop, start, restart для go-api

Демонстрация команд жизненного цикла контейнера: остановка `go-api`, проверка что остался только Prometheus и Grafana, повторный запуск и перезапуск.

```bash
docker stop go-api
docker ps
docker start go-api
docker ps
docker restart go-api
docker ps
```

![stop start restart go-api](img/img27.png)

---

### docker pause, unpause для grafana

Приостановка контейнера `grafana` (статус `Paused`) и возобновление работы.

```bash
docker pause grafana
docker ps
docker unpause grafana
docker ps
```

![pause unpause grafana](img/img28.png)

---

### docker ps --format

Вывод запущенных контейнеров в форматированном виде: имя контейнера и используемый образ.

```bash
docker ps --format "table {{.Names}}\t{{.Image}}"
```

![docker ps --format](img/img29.png)

---

### docker tag

Создание тега для образа `go-api:latest` перед публикацией на DockerHub.

```bash
docker tag go-api:latest ustsin/go-monitoring-app:latest
docker images
```

![docker tag](img/img30.png)

---

### docker push на DockerHub (ошибка авторизации)

Попытка публикации образа `ustsin/go-monitoring-app:latest` — Docker Hub возвращает ошибку авторизации (`insufficient_scope`). Для решения необходимо выполнить `docker login`.

```bash
docker push ustsin/go-monitoring-app:latest
```

![docker push ошибка](img/img31.png)

---

### docker push на DockerHub (после авторизации)

После выполнения `docker login` и повторной попытки — образ успешно загружается на DockerHub. Видно, что `go-api:latest` и `ustsin/go-monitoring-app:latest` указывают на один и тот же образ (одинаковый ID `3e72c8e95007`).

```bash
docker images | grep go-api
```

![docker images go-api](img/img32.png)

---

## Этап 4. Сетевое взаимодействие (docker network)

### docker network ls — начальное состояние

Просмотр всех сетей сразу после запуска проекта. Присутствуют стандартные сети: `bridge`, `host`, `none`, а также автоматически созданная Docker Compose сеть `go-prometheus-monitoring_go-network`.

```bash
docker network ls
```

![docker network ls начальное](img/img34.png)

---

### docker network inspect bridge

Детальная информация о стандартной сети `bridge`: подсеть `172.17.0.0/16`, шлюз `172.17.0.1`, драйвер `bridge`, MTU 1500.

```bash
docker network inspect bridge
```

![docker network inspect bridge](img/img35.png)

---

### docker network inspect host

Информация о сети `host` — контейнеры в этой сети используют сетевой стек хостовой машины напрямую. Раздел `Containers` пустой, так как ни один контейнер не подключён к host-сети.

```bash
docker network inspect host
```

![docker network inspect host](img/img36.png)

---

### docker network inspect none

Информация о сети `none` — контейнеры в этой сети полностью изолированы от сети. Драйвер `null`, конфигурация IP отсутствует.

```bash
docker network inspect none
```

![docker network inspect none](img/img37.png)

---

### Inspect сети проекта go-network — часть 1

Детальная информация о сети `go-prometheus-monitoring_go-network`, созданной Docker Compose. Подсеть `172.18.0.0/16`, драйвер `bridge`, метки compose-проекта.

```bash
docker network inspect go-prometheus-monitoring_go-network
```

![inspect go-network часть 1](img/img38.png)

---

### Inspect сети проекта go-network — часть 2

Продолжение вывода: IP-адреса всех трёх контейнеров в сети — `prometheus` (172.18.0.2), `go-api` (172.18.0.3), `grafana` (172.18.0.4).

![inspect go-network часть 2](img/img39.png)

---

### Создание bridge-сети my_bridge и запуск alpine1

Создание собственной bridge-сети `my_bridge` и запуск контейнера `alpine1` в этой сети. Docker автоматически загружает образ `alpine:latest`.

```bash
docker network create my_bridge
docker network ls
docker run -dit --name alpine1 --network my_bridge alpine sh
```

![network create my_bridge и alpine1](img/img40.png)

---

### Inspect my_bridge с контейнером alpine1

Информация о сети `my_bridge`: подсеть `172.19.0.0/16`, контейнер `alpine1` с IP `172.19.0.2`.

```bash
docker network inspect my_bridge
```

![inspect my_bridge с alpine1](img/img41.png)

---

### Отключение контейнера от сети

Отключение `alpine1` от сети `my_bridge` и проверка — раздел `Containers` теперь пустой, подсеть осталась `172.19.0.0/16`.

```bash
docker network disconnect my_bridge alpine1
docker network inspect my_bridge
```

![network disconnect alpine1](img/img42.png)

---

### Создание второй bridge-сети и запуск трёх контейнеров

Создание `my_bridge2` и запуск трёх контейнеров (`alpine2`, `alpine3`, `alpine4`) в этой сети.

```bash
docker network create my_bridge2
docker run -dit --name alpine2 --network my_bridge2 alpine sh
docker run -dit --name alpine3 --network my_bridge2 alpine sh
docker run -dit --name alpine4 --network my_bridge2 alpine sh
```

![network create my_bridge2 и три контейнера](img/img43.png)

---

### Inspect my_bridge2 — IP-адреса контейнеров

Информация о сети `my_bridge2`: подсеть `172.20.0.0/16`. Все три контейнера подключены — `alpine2` (172.20.0.2), `alpine3` (172.20.0.3), `alpine4` (172.20.0.4).

```bash
docker network inspect my_bridge2
```

![inspect my_bridge2](img/img44.png)

---

### Пинг между контейнерами

Подключение к `alpine2` и пинг `alpine3` (172.20.0.3) и `alpine4` (172.20.0.4) — связь между контейнерами в одной сети работает, 0% потерь пакетов.

```bash
docker exec -it alpine2 sh
/ # ping -c 3 172.20.0.3
/ # ping -c 3 172.20.0.4
```

![ping между контейнерами](img/img45.png)

---

### Инициализация Swarm и создание overlay-сети my_overlay

Инициализация Docker Swarm, создание overlay-сети `my_overlay` и проверка списка сетей. Overlay-сети работают на уровне Swarm (`scope: swarm`).

```bash
docker swarm init
docker network create --driver overlay my_overlay
docker network ls
```

![swarm init и overlay my_overlay](img/img46.png)

---

### Inspect overlay my_overlay

Информация о сети `my_overlay`: driver `overlay`, scope `swarm`, подсеть `10.0.1.0/24`, шлюз `10.0.1.1`.

```bash
docker network inspect my_overlay
```

![inspect my_overlay](img/img47.png)

---

### Создание второй overlay-сети my_overlay2

Создание `my_overlay2` и проверка списка сетей — обе overlay-сети появились со scope `swarm`.

```bash
docker network create --driver overlay my_overlay2
docker network ls
```

![network create my_overlay2](img/img48.png)

---

### Inspect overlay my_overlay2

Информация о сети `my_overlay2`: подсеть `10.0.2.0/24`, шлюз `10.0.2.1`.

```bash
docker network inspect my_overlay2
```

![inspect my_overlay2](img/img49.png)

---

### Удаление overlay-сети my_overlay2

Удаление `my_overlay2` и проверка — сеть исчезла из списка.

```bash
docker network rm my_overlay2
docker network ls
```

![network rm my_overlay2](img/img50.png)

---

### Попытка создать сеть host

Попытка создать дополнительную host-сеть — Docker возвращает ошибку, так как host-сеть может существовать только в единственном экземпляре.

```bash
docker network create --driver host my_host
```

> **Результат:** `Error response from daemon: only one instance of "host" network is allowed`

![попытка создать host сеть](img/img51.png)

---

### docker tag и docker push на DockerHub (успешно)

После выполнения `docker login` образ `ustinbuhovets/go-monitoring-app:latest` успешно опубликован на DockerHub — все три слоя загружены (`Pushed`).

```bash
docker tag go-api:latest ustinbuhovets/go-monitoring-app:latest
docker push ustinbuhovets/go-monitoring-app:latest
docker images
```

![docker push успешно](img/img52.png)

---

### Образ на DockerHub

Образ `ustinbuhovets/go-monitoring-app` появился в репозиториях на `hub.docker.com` — публичный, опубликован около 13 часов назад.

![DockerHub репозиторий](img/img53.png)

![](img/img54.png)

![](img/img55.png)

![](img/img56.png)

---

## Итог

В ходе лабораторной работы были выполнены:

- Установка Docker и проверка работоспособности через `hello-world`
- Запуск контейнера `docker/getting-started` с пробросом порта
- Освоение команд жизненного цикла контейнера: `ps`, `images`, `stop`, `start`, `logs`, `inspect`
- Клонирование репозитория `geometric_lib` и написание скрипта `app.py`
- Создание `Dockerfile` для Python-приложения на базе `python:3.9-slim`
- Сборка образа `geometric_app` командой `docker build`
- Запуск контейнера с передачей параметров через переменные окружения (`-e FIGURE`, `-e PARAM1`)
- Клонирование проекта `go-prometheus-monitoring` — Go REST API с мониторингом
- Изучение многоэтапного Dockerfile для Go-приложения (`golang:1.24-alpine` → `alpine:3.17`)
- Запуск трёхконтейнерного приложения через Docker Compose: Go API, Prometheus, Grafana
- Проверка экспорта метрик через эндпоинт `/metrics` и веб-интерфейс Prometheus
- Демонстрация команд управления контейнерами: `stop`, `start`, `restart`, `pause`, `unpause`
- Создание тега образа и публикация на DockerHub
- Изучение сетей Docker: `bridge`, `host`, `none`, `overlay`
- Создание пользовательских сетей `my_bridge`, `my_bridge2`, `my_overlay`, `my_overlay2`
- Запуск контейнеров `alpine` в пользовательских сетях и проверка связи между ними через `ping`
- Инициализация Docker Swarm для работы с overlay-сетями
- Демонстрация ограничений: только один экземпляр `host`-сети допустим
