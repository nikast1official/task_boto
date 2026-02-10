# URL Shortener

**Репозиторий:** [https://github.com/nikast1official/task_boto](https://github.com/nikast1official/task_boto)

Сервис для сокращения ссылок на Python (FastAPI + SQLite). Тестовое задание Middle Backend Developer.

---

## Содержание

- [Требования](#требования)
- [Установка и запуск](#установка-и-запуск)
- [Проверка работы](#проверка-работы)
- [Тестирование](#тестирование)
- [API и HTTP-коды](#api-и-http-коды)
- [Логирование](#логирование)
- [Структура проекта](#структура-проекта)
- [Письмо с комментариями](#письмо-с-комментариями)
- [Рекомендации по коммитам](#рекомендации-по-коммитам)
- [Решение проблем](#решение-проблем)

---

## Требования

- **Python 3.12** или выше ([скачать](https://www.python.org/downloads/))
- **pip** (обычно идёт с Python; проверить: `pip --version`)

Проверка версии Python:

```bash
python --version
# или
python3 --version
```

Должно быть не ниже 3.12.

---

## Установка и запуск

Инструкция рассчитана на то, что любой человек может склонировать репозиторий и запустить проект с нуля.

### Шаг 1. Клонирование репозитория

```bash
git clone https://github.com/nikast1official/task_boto.git
cd task_boto
```

Если репозиторий скачан архивом — распакуйте его и откройте папку в терминале:

```bash
cd task_boto
```

### Шаг 2. Виртуальное окружение (рекомендуется)

**Windows (cmd или PowerShell):**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

В начале строки должно появиться `(venv)`.

### Шаг 3. Установка зависимостей

В корне проекта (там, где лежит `requirements.txt`):

```bash
pip install -r requirements.txt
```

Для тестов дополнительно (если не установилось из requirements):

```bash
pip install pytest httpx
```

### Шаг 4. Запуск приложения

Один из способов:

**Способ 1 (предпочтительный):**

```bash
python run.py
```

**Способ 2:**

```bash
python -m src.url_shortener.main
```

**Способ 3 (с автоперезагрузкой при изменении кода):**

```bash
cd src
uvicorn url_shortener.api:app --reload --host 0.0.0.0 --port 8000
cd ..
```

В консоли должно появиться что-то вроде:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Приложение доступно по адресу: **http://localhost:8000**

### Шаг 5. Проверка через браузер

Откройте в браузере:

- **http://localhost:8000** — информация об API
- **http://localhost:8000/docs** — интерактивная документация (Swagger)
- **http://localhost:8000/health** — проверка здоровья сервиса (должен вернуть JSON с `"status": "healthy"`)

Если все три страницы открываются — приложение запущено корректно.

---

## Проверка работы

### Быстрая проверка через curl (или через Swagger на /docs)

1. **Health check:**

```bash
curl http://localhost:8000/health
```

Ожидается: `{"status":"healthy","version":"1.0.0","total_urls":0}` (или другое число `total_urls`).

2. **Создать короткую ссылку:**

```bash
curl -X POST "http://localhost:8000/shorten" -H "Content-Type: application/json" -d "{\"url\": \"https://github.com\"}"
```

В ответе будут поля `short_code` и `short_url`. Скопируйте `short_code` (например, `aBc123`).

3. **Редирект (должен вернуть HTTP 302):**

```bash
curl -I "http://localhost:8000/aBc123"
```

Замените `aBc123` на ваш `short_code`. В заголовках должен быть `HTTP/1.1 302 Found` и `location: https://github.com`.

4. **Статистика:**

```bash
curl "http://localhost:8000/stats/aBc123"
```

Должен вернуться JSON с полями `short_code`, `original_url`, `clicks`, `created_at`, `last_accessed`.

### Проверка окружения (опционально)

В другом терминале (не останавливая приложение):

```bash
python check_setup.py
```

Скрипт проверяет версию Python, наличие зависимостей и структуру проекта.

---

## Тестирование

Все тесты запускаются через **pytest**. Запускать из корня проекта (где лежит папка `tests/`).

> **Windows:** если команда `pytest` не находится, используйте `python -m pytest` (например: `python -m pytest -v`).

### Запуск всех тестов

```bash
pytest
# или на Windows, если pytest не в PATH:
python -m pytest
```

### Подробный вывод

```bash
pytest -v
# или:
python -m pytest -v
```

### С отчётом о покрытии

```bash
pytest --cov=src/url_shortener --cov-report=term-missing
# или: python -m pytest --cov=src/url_shortener --cov-report=term-missing
```

### Отдельные модули

```bash
pytest tests/test_api.py
pytest tests/test_service.py
pytest tests/test_database.py
pytest tests/test_utils.py
# или: python -m pytest tests/test_api.py
```

### Конкретный тест

```bash
pytest tests/test_api.py::TestShortenEndpoint::test_shorten_valid_url -v
# или: python -m pytest tests/test_api.py::TestShortenEndpoint::test_shorten_valid_url -v
```

Все тесты используют временную БД и не трогают рабочую базу. Ожидается, что все тесты проходят (зелёный вывод).

---

## API и HTTP-коды

Базовый URL: `http://localhost:8000` (или ваш хост/порт).

| Метод | Путь | Описание | Успешный код |
|-------|------|----------|--------------|
| POST | `/shorten` | Создать короткий URL | 201 Created |
| GET | `/{code}` | Редирект на исходный URL | 302 Found |
| GET | `/stats/{code}` | Статистика по короткой ссылке | 200 OK |
| PUT | `/{code}` | Обновить целевой URL | 200 OK |
| DELETE | `/{code}` | Удалить короткую ссылку | 200 OK |
| GET | `/api/urls` | Список всех URL (с пагинацией) | 200 OK |
| GET | `/health` | Проверка состояния сервиса | 200 OK |

Коды ошибок: **400** (некорректный запрос), **404** (код не найден), **422** (ошибка валидации), **500** (внутренняя ошибка).

### POST /shorten

Тело запроса (JSON):

```json
{
  "url": "https://example.com/very/long/url",
  "custom_code": "mylink"
}
```

Поле `custom_code` необязательно. Если не указано, короткий код генерируется автоматически.

Ответ (201):

```json
{
  "short_code": "mylink",
  "short_url": "http://localhost:8000/mylink",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00"
}
```

Пример:

```bash
curl -X POST "http://localhost:8000/shorten" -H "Content-Type: application/json" -d "{\"url\": \"https://example.com\", \"custom_code\": \"mylink\"}"
```

### GET /{code}

Выполняет редирект на исходный URL. Ответ: **302 Found**, заголовок `Location` — исходный URL. Счётчик переходов увеличивается.

Пример:

```bash
curl -L "http://localhost:8000/mylink"
```

`-L` — следовать редиректу.

### GET /stats/{code}

Ответ (200):

```json
{
  "short_code": "mylink",
  "original_url": "https://example.com",
  "clicks": 42,
  "created_at": "2024-01-01T12:00:00",
  "last_accessed": "2024-01-02T15:30:00"
}
```

### PUT /{code}

Тело (JSON): `{"url": "https://new-destination.com"}`. Ответ (200): `{"message": "URL updated successfully", "short_code": "..."}`.

### DELETE /{code}

Ответ (200): `{"message": "URL deleted successfully", "short_code": "..."}`.

### GET /api/urls

Параметры: `limit` (по умолчанию 100), `offset` (по умолчанию 0). Ответ (200) — список URL и поля `total`, `limit`, `offset`.

### GET /health

Ответ (200): `{"status": "healthy", "version": "1.0.0", "total_urls": N}`.

Полное описание и возможность вызвать любой endpoint — в **http://localhost:8000/docs**.

---

## Логирование

Все важные события логируются.

- **Куда пишется:** консоль (стандартный вывод) и файл `logs/app.log`. Папка `logs/` создаётся при первом запуске.
- **Уровни:** INFO (обычные операции), WARNING (некорректные запросы, не найденные коды), ERROR (ошибки БД, исключения).
- **Что логируется:** создание/обновление/удаление ссылок, переходы по коротким ссылкам, ошибки валидации и доступа к БД.

Просмотр логов:

- **Windows:** `type logs\app.log`
- **Linux/macOS:** `tail -f logs/app.log`

Уровень детализации и путь к файлу задаются в конфигурации (см. раздел «Конфигурация» ниже).

---

## Структура проекта

```
task_boto/
├── src/
│   └── url_shortener/
│       ├── __init__.py
│       ├── api.py          # FastAPI: маршруты и обработчики
│       ├── config.py       # Настройки приложения
│       ├── database.py     # Работа с SQLite (без ORM)
│       ├── logger.py       # Настройка логирования
│       ├── main.py         # Точка входа (uvicorn)
│       ├── models.py       # Модели данных
│       ├── schemas.py      # Pydantic-схемы запросов/ответов
│       ├── service.py      # Бизнес-логика сокращения URL
│       └── utils.py        # Валидация URL, генерация кодов
├── tests/
│   ├── conftest.py         # Фикстуры pytest (временная БД, клиент)
│   ├── test_api.py         # Тесты API
│   ├── test_database.py    # Тесты БД
│   ├── test_service.py     # Тесты сервиса
│   └── test_utils.py       # Тесты утилит
├── data/                   # Создаётся при первом запуске (SQLite)
├── logs/                   # Создаётся при первом запуске (логи)
├── pyproject.toml          # Метаданные и зависимости проекта
├── requirements.txt       # Список зависимостей для pip
├── run.py                  # Удобный запуск: python run.py
├── check_setup.py          # Проверка окружения
├── test_api_manual.py      # Ручная проверка API (при запущенном сервере)
└── README.md               # Этот файл
```

Слои приложения: **API (FastAPI)** → **Service (бизнес-логика)** → **Database (SQLite)**. Модели и схемы используются на всех уровнях.

---

## Письмо с комментариями

Ниже — комментарии к реализации: что сделано, ограничения и возможное развитие проекта.

### Что реализовано

**Обязательный функционал:**

- **POST /shorten** — сокращение длинного URL, генерация уникального короткого кода (6 символов по умолчанию).
- **GET /{code}** — редирект на исходный URL с HTTP 302 и увеличением счётчика переходов.
- Валидация URL (схема http/https, корректный формат).
- Хранение в **SQLite без ORM** (стандартная библиотека `sqlite3`), с индексами по `short_code` и `created_at`.
- **Логирование** операций в файл и в консоль.
- **Тесты** (pytest): утилиты, БД, сервис, API, в том числе сценарии «от создания до удаления».

**Дополнительно (бонус):**

- Свой короткий код (**custom_code**) при создании ссылки.
- **GET /stats/{code}** — статистика: клики, дата создания, последний переход.
- **PUT /{code}** — изменение целевого URL без смены короткого кода.
- **DELETE /{code}** — удаление записи.
- **GET /api/urls** — список всех сокращённых URL с пагинацией.
- **GET /health** — проверка состояния сервиса.

**Архитектура и код:**

- Разделение на слои: API → Service → Database.
- Сервисный слой не привязан к FastAPI (удобно тестировать и переиспользовать).
- Валидация через Pydantic, типизация (type hints).
- Работа с БД через context managers (корректные commit/rollback и закрытие соединений).
- Нормализация URL (например, срез завершающего слеша) и учёт дубликатов: для одного и того же длинного URL по умолчанию возвращается уже существующая короткая ссылка.

### Ограничения и компромиссы

1. **SQLite и конкурентность.** Для задания SQLite удобен; при высокой нагрузке на запись лучше перейти на PostgreSQL (или другую СУБД) с пулом соединений.
2. **Нет аутентификации.** API публичное. В продакшене имеет смысл добавить API-ключи или OAuth/JWT и привязывать ссылки к пользователям.
3. **Нет rate limiting.** Возможны злоупотребления. В продакшене — лимиты по IP/пользователю (например, через middleware или nginx).
4. **Генерация кодов.** Сейчас — случайные 6 символов (достаточно для миллионов ссылок, при коллизии — повторная попытка). Для очень больших объёмов можно рассмотреть схему на основе счётчика в base62 или увеличение длины кода.
5. **Нет проверки URL на вредоносность.** В продакшене — интеграция с сервисами вроде Google Safe Browsing или аналогами.
6. **Ссылки не имеют TTL.** В текущей версии они не истекают; при необходимости можно добавить поле `expires_at` и фоновую очистку.

### Как бы развивал проект для продакшена

- **Инфраструктура:** Docker Compose (приложение, PostgreSQL, Redis, nginx), при росте — оркестрация (Kubernetes), CI/CD (например, GitHub Actions).
- **БД:** переход на PostgreSQL, пул соединений, при необходимости — реплики для чтения.
- **Кеш:** Redis для маппинга short_code → URL и для счётчиков/ограничений.
- **Безопасность:** аутентификация (JWT/OAuth2), rate limiting, проверка URL, HTTPS за reverse proxy.
- **Мониторинг:** метрики (Prometheus), логи и алерты (Sentry и т.п.), health checks уже есть.
- **Доп. фичи:** TTL ссылок, QR-коды, кастомные домены, расширенная аналитика (гео, referrer), веб-интерфейс для управления.

### Технические решения

- **FastAPI** — автоматическая OpenAPI-документация, встроенная валидация (Pydantic), высокая производительность.
- **Без ORM** — по условию задания; даёт прямой контроль над SQL и прозрачность запросов.
- **Context managers для БД** — гарантированный rollback при ошибке и закрытие соединения, меньше дублирования кода.
- **Тесты** — отдельная временная БД на тест, изоляция сценариев; тесты API через `TestClient` FastAPI.

Проект показывает умение проектировать REST API, разделять слои, писать тестируемый код, работать с SQLite без ORM и учитывать ограничения и дальнейшее развитие сервиса.

---

## Рекомендации по коммитам

Чтобы история коммитов выглядела осмысленно, можно разнести изменения по коммитам так:

1. **Initial project setup** — `pyproject.toml`, `requirements.txt`, `.gitignore`, структура каталогов.
2. **Add configuration and logging** — `config.py`, `logger.py`, базовая настройка.
3. **Implement database layer** — `models.py`, `database.py` (таблицы, индексы, CRUD).
4. **Add service layer and utils** — `utils.py`, `service.py` (логика сокращения, валидация, статистика).
5. **Implement REST API** — `schemas.py`, `api.py`, `main.py`, `run.py` (все эндпоинты).
6. **Add test suite** — `tests/` (pytest, фикстуры, тесты API/сервиса/БД/утилит).
7. **Add README and documentation** — один полный `README.md` (этот файл).

Пример одного коммита с полным описанием:

```bash
git add .
git commit -m "Add README and documentation

Single README with: clone/install/run instructions, testing guide,
API reference and HTTP codes, logging description, project structure,
commentary letter, and troubleshooting."
```

Осмысленность коммитов проверяется по сообщениям и по тому, что по ним можно понять эволюцию проекта.

---

## Решение проблем

**Ошибка «python не является внутренней или внешней командой» (Windows):**  
Установите Python 3.12+ с [python.org](https://www.python.org/downloads/) и отметьте «Add Python to PATH». Перезапустите терминал.

**ModuleNotFoundError при запуске или тестах:**  
Запускайте команды из корня проекта (где лежат `run.py` и папка `tests/`). Убедитесь, что активировано виртуальное окружение и установлены зависимости: `pip install -r requirements.txt`.

**Порт 8000 занят:**  
Запуск на другом порту: `uvicorn url_shortener.api:app --port 8001` (из каталога `src/`). Или задайте `PORT=8001` в `.env` (см. `.env.example`).

**База данных не создаётся:**  
Проверьте права на запись в каталог проекта. При необходимости создайте папку вручную: `mkdir data` (Linux/macOS) или `md data` (Windows).

**Тесты падают:**  
Запускайте из корня: `python -m pytest -v` (на Windows предпочтительно так). Убедитесь, что не запущено другое приложение, использующее ту же БД в `data/`, и что установлены pytest и httpx: `pip install pytest httpx`.

---

## Конфигурация

Настройки можно задать переменными окружения или файлом `.env` (скопируйте `.env.example` в `.env` и отредактируйте):

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `HOST` | Хост сервера | `0.0.0.0` |
| `PORT` | Порт | `8000` |
| `DATABASE_PATH` | Путь к файлу SQLite | `data/urls.db` |
| `SHORT_CODE_LENGTH` | Длина автогенерируемого кода | `6` |
| `BASE_URL` | Базовый URL для коротких ссылок | `http://localhost:8000` |
| `LOG_LEVEL` | Уровень логов (DEBUG, INFO, WARNING, ERROR) | `INFO` |
| `LOG_FILE` | Путь к файлу логов | `logs/app.log` |

После изменения `.env` перезапустите приложение.

---

## Лицензия и автор

Проект создан как тестовое задание для позиции Middle Backend Developer (Python). Свободен для использования в учебных целях.

Репозиторий: [https://github.com/nikast1official/task_boto](https://github.com/nikast1official/task_boto)
