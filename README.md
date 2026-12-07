
## Настройка облачного хранилища

Скрипт `storage/storage_demo.py` работает с S3-совместимым хранилищем (для проверки используется MinIO): создает bucket, загружает `uploads/matches.csv` с метаданными, выводит список объектов с префиксом `lab9/` и скачивает файл обратно.

Нужные переменные (см. `.env.example`): `STORAGE_ENDPOINT`, `STORAGE_BUCKET`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`, `STORAGE_REGION`.

Запуск:

```
cp .env.example .env    # заполнить свои значения
pip install -r storage/requirements.txt
python storage/storage_demo.py
```

Файл `.env` добавлен в `.gitignore`, публиковать его, ключи и пароли запрещено. В GitHub Actions ключи берутся из секретов репозитория (workflow **Storage test (MinIO)**).
# cloud-project

Учебный проект по дисциплине «Основы облачных технологий».

## Запуск в Docker

Сборка образа:

```bash
docker build -t cloud-project:v1 .
```

Запуск контейнера (порт 5000 в контейнере пробрасывается на порт 8080 на хосте):

```bash
docker run -d --name cloud-app -p 8080:5000 cloud-project:v1
```

Проверка:

```bash
docker ps
docker logs cloud-app
curl http://localhost:8080
```

Должна вывестись строка `Cloud project is running in Docker!`

Можно поменять название приложения через переменную окружения:

```bash
docker run -d --name cloud-app-env -p 8081:5000 -e APP_NAME="My Docker App" cloud-project:v1
```

Остановка и запуск:

```bash
docker stop cloud-app
docker start cloud-app
```

## Развертывание на виртуальной машине

Проверялось на Ubuntu 24.04. Порт приложения - 5000.

```bash
# 1. Установить нужные пакеты
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv

# 2. Склонировать репозиторий
git clone https://github.com/Nepreff/cloud-project.git
cd cloud-project

# 3. Создать виртуальное окружение и поставить зависимости
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Задать настройки (необязательно)
export APP_NAME="Cloud project on VM"

# 5. Запустить
python app.py
```

Проверка из второй консоли:

```bash
ss -ltnp | grep 5000
curl http://127.0.0.1:5000
```

Для доступа с хоста нужно открыть порт 5000 (при NAT - сделать проброс порта) и зайти на `http://IP_ВМ:5000`.

Обновление кода:

```bash
git status
git pull
```

## Автоматические проверки

В проекте настроен CI на GitHub Actions (файл `.github/workflows/ci.yml`, workflow **Project CI**).

Запускается при `push`, `pull_request` и вручную (`workflow_dispatch`). На runner `ubuntu-latest` для Python 3.11 и 3.12:
1. ставятся зависимости из `requirements-dev.txt`;
2. Ruff проверяет код (`ruff check app.py tests`);
3. pytest запускает тесты из `tests/`.

Локальная проверка перед push:

```
python -m pip install -r requirements-dev.txt
python -m ruff check app.py tests
python -m pytest -q
```

Статус проверок: https://github.com/Nepreff/cloud-project/actions/workflows/ci.yml

## Сборка Docker-образа в GitHub Actions

Workflow **Docker Image CI** (`.github/workflows/docker-build.yml`) запускается при `push`, `pull_request` и вручную.

- собирает образ через Docker Buildx (`docker/build-push-action`, `push: false`, `load: true`), в реестр ничего не отправляется;
- тег образа: `cloud-project-rio:ci-<номер запуска>`;
- шаг *Inspect image* показывает образ и его размер;
- *Smoke test* запускает контейнер и проверяет `GET /health` (ответ `{"status":"ok"}`);
- для ускорения включен кэш слоев BuildKit (`cache-from/cache-to: type=gha`).

Локально то же самое:

```
docker build -t cloud-project-rio:local .
docker run -d -p 8080:5000 cloud-project-rio:local
curl http://localhost:8080/health
```

**Типовая ошибка.** Если в Dockerfile опечатка в имени файла (например `COPY requirments.txt .`), шаг *Build image* падает с ошибкой `"/requirments.txt": not found`. В логе указана строка Dockerfile, где ошибка.

## Итоговый CI/CD-пайплайн (версия 1.0)

Схема: код в GitHub -> **unit-tests** (pytest) и **iac-check** (Terraform fmt/init/validate) параллельно -> **k8s-smoke** (сборка образа `cloud-demo:final`, временный кластер kind, Deployment из `k8s/`, проверка `/health` и `/version`).

k8s-smoke запускается только если оба первых задания прошли (`needs: [unit-tests, iac-check]`).

Локальный запуск:

```
pip install -r requirements-dev.txt
python -m pytest -q
python app.py
curl http://localhost:5000/health   # {"status": "ok"}
curl http://localhost:5000/version  # {"version": "1.0"}
```

Каталоги:
- `k8s/` - Deployment (3 реплики, readiness/liveness по `/health`) и Service типа ClusterIP;
- `infra/` - Terraform-конфигурация (провайдер local, учебный ресурс).

Ограничения: кластер kind временный и удаляется после запуска, это проверка, а не постоянное развёртывание. Встроенный сервер Flask только для учебного стенда.

Workflow: https://github.com/Nepreff/cloud-project/actions/workflows/final-ci.yml
