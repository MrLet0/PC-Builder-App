# PC Builder API

Backend для мобильного приложения PC Builder с авторизацией и проверкой совместимости комплектующих.

## 🚀 Быстрый старт

### Требования
- Python 3.12+
- PostgreSQL 18
- Виртуальное окружение `.venv` в корне проекта

### Установка зависимостей
```bash
source ../.venv/bin/activate
pip install -r ../requirements.txt
```

### Настройка базы данных
1. Убедитесь что PostgreSQL запущен
2. Создайте базу данных `catalog`
3. Скопируйте `.env.example` в `.env` и настройте параметры

### Запуск сервера
```bash
python -m uvicorn app.main:app --reload --port 8000
```

API будет доступно на `http://127.0.0.1:8000`
Swagger документация: `http://127.0.0.1:8000/docs`

### Запуск тестов
```bash
./run_tests.sh              # Linux/macOS
python -m pytest tests/ -q  # Windows
```

## 📁 Структура проекта

```
backend/
├── app/
│   ├── api/
│   │   ├── dependencies.py      # Зависимости FastAPI (get_db, get_current_user)
│   │   └── routes/              # API endpoints
│   │       ├── auth.py          # Регистрация/вход
│   │       ├── builds.py        # CRUD сборок
│   │       ├── catalog.py       # Каталог комплектующих
│   │       └── compatibility.py # Проверка совместимости
│   ├── core/
│   │   ├── config.py            # Настройки из .env
│   │   └── logging_config.py    # Настройка журналирования
│   ├── db/
│   │   └── session.py           # Подключение к БД
│   ├── models/                  # ORM модели SQLAlchemy
│   │   ├── user.py
│   │   ├── build.py             # сборка + промежуточная таблица build_components
│   │   └── catalog.py           # 9 моделей каталога
│   ├── repositories/            # Слой работы с БД
│   │   ├── user_repository.py
│   │   ├── build_repository.py
│   │   └── catalog_repository.py
│   ├── schemas/                 # Pydantic схемы валидации
│   │   ├── user.py
│   │   ├── build.py
│   │   └── __init__.py          # Общие схемы
│   ├── services/                # Бизнес-логика
│   │   ├── auth_service.py
│   │   ├── build_service.py
│   │   └── compatibility_service.py  # Движок проверки
│   ├── utils/
│   │   └── security.py          # JWT, хеширование паролей
│   └── main.py                  # Главный файл приложения
├── migrations/                  # Alembic-миграции
│   ├── env.py                   # Конфигурация (URL берётся из .env)
│   └── versions/                # Файлы миграций
├── tests/
│   └── test_api.py              # 21 автотест (PostgreSQL)
├── alembic.ini                  # Конфигурация Alembic
└── run_tests.sh                 # Скрипт запуска тестов
```

## 🗄️ База данных

### Таблицы (12 штук)

**Пользователи и сборки:**
- `users` - пользователи
- `builds` - сборки ПК (название, описание, владелец, даты)
- `build_components` - промежуточная таблица связи сборки и комплектующего:
  `build_id` (FK → `builds`, CASCADE), `component_type`, `component_id`.
  Уникальность пары (`build_id`, `component_type`) не даёт добавить два
  комплектующих одного типа; CHECK ограничивает `component_type`
  известным набором значений.

**Каталог комплектующих (9 таблиц):**
- `cpu` - процессоры
- `gpu` - видеокарты
- `motherboard` - материнские платы
- `ram` - оперативная память
- `storage` - накопители
- `psu` - блоки питания
- `pc_case` - корпуса
- `air_cooler` - воздушные кулеры
- `aio_cooler` - жидкостные СВО

### Связи
- `users` → `builds` (1:N) с `ON DELETE CASCADE`
- `builds` ↔ `build_components` (1:N) с `ON DELETE CASCADE`
- `builds` ↔ каталог через `build_components` — связь **N:M**
  (одна сборка содержит много комплектующих, одна позиция каталога может
  входить во многие сборки)

### Индексы

Индексы заведены только под реальные сценарии, без тотальной индексации:
- `users(email)`, `users(username)` — уникальность и поиск при входе
- `builds(owner_id)` — список сборок пользователя
- `build_components(build_id)` — загрузка комплектующих сборки
- каталог: `manufacturer` (фильтр), `socket` у `cpu`/`motherboard`
  (проверка совместимости), `ram(type)`, `storage(category)`, `psu(wattage)`

### Миграции (Alembic)

Схема разворачивается только посредством миграций Alembic — без ручного
создания таблиц. Конфигурация подключения берётся из `.env`
(см. `.env.example`), поэтому пароль от БД не хранится в `alembic.ini`.

```bash
# применить все миграции к пустой базе
python -m alembic upgrade head
# откатить последнюю миграцию
python -m alembic downgrade -1
# показать историю
python -m alembic history
```

Миграции:
- `initial schema` — все таблицы (users, builds, build_components, каталог)
- `add build_components timestamps` — добавление колонки `created_at`
- `add catalog indexes and component type check` — индексы каталога и
  CHECK-ограничение на `build_components.component_type`

После развёртывания схемы загрузить начальные данные каталога рекомендуемым
скриптом из корня проекта (`python tools/apply_seed.py`): он очищает таблицы
каталога и применяет сид целиком, поэтому повторный запуск не создаёт
дубликатов. Цены в сиде ориентировочные — для приблизительного расчёта итога
сборки. Альтернатива `psql` ниже подходит только для чистой БД (INSERT'ы
сида не идемпотентны):

```bash
psql -h 127.0.0.1 -U postgres -d catalog -f ../data/db/catalog_seed.sql
```

### Фотографии комплектующих

Колонка `image_path` в таблицах каталога хранит путь относительно корня
проекта: `data/assets/cpu/1.jpg`. Сервер раздаёт каталог `data/assets` по
`GET /media/<путь>`, поэтому клиент, у которого файлов нет локально (APK),
забирает их оттуда:

```bash
curl -I http://127.0.0.1:8000/media/cpu/1.jpg
```

Подбор и скачивание фотографий — `tools/fetch_component_images.py` в корне
проекта: `--dry-run` примерка без записи в БД, `--apply` запись путей,
`--emit-seed-sql` генерация SQL-блока для `../data/db/catalog_seed.sql`.
Если у позиции нет фото или файл не найден, каталог показывает заглушку.

## 🔐 Авторизация

JWT токены с Bearer авторизацией:
- Регистрация: `POST /api/v1/auth/register`
- Вход: `POST /api/v1/auth/login`
- Защищенные endpoints требуют заголовок `Authorization: Bearer <token>`

## 🔧 API Endpoints

### Авторизация
- `POST /api/v1/auth/register` - регистрация
- `POST /api/v1/auth/login` - вход

### Сборки (требуется авторизация)
- `GET /api/v1/builds` - список сборок пользователя
- `POST /api/v1/builds` - создать сборку
- `GET /api/v1/builds/{id}` - получить сборку
- `PUT /api/v1/builds/{id}` - обновить сборку
- `DELETE /api/v1/builds/{id}` - удалить сборку

### Каталог
- `GET /api/v1/catalog/{category}` - список комплектующих
  - Параметры: `search`, `sort_by`, `order`, `limit`, `offset` + поля фильтров
  - Категории: `cpus`, `gpus`, `motherboards`, `ram`, `storage`, `psus`, `cases`, `air-coolers`, `aio-coolers`

### Совместимость
- `POST /api/v1/compatibility/check` - проверка совместимости
  - Возвращает статус для каждого компонента: `compatible`, `warning`, `incompatible`

### Система
- `GET /api/v1/health` - статус API
- `GET /api/v1/health/db` - статус подключения к БД

## ✅ Выполненные требования

### Кейс 2: API (100%)
- ✅ Версионирование `/api/v1/`
- ✅ Отдельные Pydantic схемы create/update/response
- ✅ Валидация типов и полей
- ✅ HTTP коды: 200, 201, 204, 401, 403, 404, 409, 422
- ✅ Обработка ошибок без раскрытия исключений
- ✅ Swagger документация

### Кейс 3: PostgreSQL (100%)
- ✅ 12 таблиц (требовалось 7+)
- ✅ Две связи 1:N (`users`→`builds`, `builds`→`build_components`)
- ✅ Связь N:M через промежуточную таблицу `build_components`
- ✅ PK, FK, UNIQUE, NOT NULL, CHECK
- ✅ Каскадное удаление и правила удаления
- ✅ Нормализация
- ✅ Обоснованные индексы (фильтры, соединения)
- ✅ Начальные данные
- ✅ Alembic: начальная миграция + две последующие

### Кейс 4: ORM (100%)
- ✅ SQLAlchemy декларативные модели
- ✅ Mapped, mapped_column
- ✅ relationships, FK
- ✅ Session через Depends
- ✅ CRUD через repositories
- ✅ Условия, сортировка, limit/offset
- ✅ commit()/rollback()
- ✅ selectinload для загрузки связей (без N+1)
- ✅ Разделение ORM и Pydantic
- ✅ Защита от SQL-инъекций

### Кейс 5: Архитектура (100%)
- ✅ Слои: routes → services → repositories → models
- ✅ Session через Depends
- ✅ Конфиг в .env
- ✅ Обработка исключений и журналирование
- ✅ 21 автотест (требовалось 5+), запускаются на PostgreSQL

### Кейс 6: Безопасность (100%)
- ✅ JWT токены
- ✅ Хеширование паролей (Argon2id через pwdlib)
- ✅ Валидация email/пароля
- ✅ Проверка уникальности при регистрации
- ✅ UNIQUE в БД
- ✅ Authorization: Bearer
- ✅ 401, 403 без лишних деталей
- ✅ Секреты в .env
- ✅ .env.example

## 🧪 Тесты

21 автоматический тест:
- Health check
- Регистрация (успех, дубликат email, несовпадение паролей)
- Вход (успех, неверный пароль)
- CRUD сборок (create, read, update, delete)
- Сборка с комплектующими (создание, замена, уникальность)
- Доступ сборки только у владельца (403 для чужого пользователя)
- Проверка авторизации
- Сохранение сборки в БД и чтение после повторного запроса
- Пагинация сборок (`limit`/`offset`)
- Валидация типа комплектующего (Pydantic + CHECK в БД)
- Пагинация, поиск и сортировка каталога

По умолчанию тесты работают на **PostgreSQL**: создаётся отдельная база
`pc_builder_test` (если её нет) и очищается между тестами. Если сервер БД
недоступен, используется SQLite как fallback. Явный адрес можно задать
переменной окружения `TEST_DATABASE_URL`.

```bash
cd backend
../.venv/Scripts/python.exe -m pytest tests/ -v
```

## 🔄 Проверка совместимости

Движок анализирует:
- CPU ↔ Motherboard (сокет, тип памяти)
- RAM ↔ Motherboard (тип, частота)
- GPU ↔ Case (длина)
- Cooling ↔ CPU (сокет, TDP)
- PSU (мощность для всей системы)
- Case ↔ Motherboard (форм-фактор)

Статусы:
- 🟢 `compatible` - полная совместимость
- 🟡 `warning` - работает, но есть ограничения
- 🔴 `incompatible` - не запустится

## 📝 Разработка

Соблюдены best practices:
- Async/await где возможно
- Type hints везде
- Документация в Swagger
- Логирование
- Обработка ошибок
- Валидация входных данных
- Транзакции с rollback
- Защита от SQL-инъекций
