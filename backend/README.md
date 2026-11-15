# PC Builder API

Backend для мобильного приложения PC Builder с авторизацией и проверкой совместимости комплектующих.

## 🚀 Быстрый старт

### Требования
- Python 3.12+
- PostgreSQL 18
- Виртуальное окружение `.mac-venv`

### Установка зависимостей
```bash
source ../.mac-venv/bin/activate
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
./run_tests.sh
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
│   │   └── config.py            # Настройки из .env
│   ├── db/
│   │   └── session.py           # Подключение к БД
│   ├── models/                  # ORM модели SQLAlchemy
│   │   ├── user.py
│   │   ├── build.py             # сборка: одна таблица со ссылками на каталог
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
├── tests/
│   └── test_api.py              # 15 автотестов
└── run_tests.sh                 # Скрипт запуска тестов
```

## 🗄️ База данных

### Таблицы (11 штук)

**Пользователи и сборки:**
- `users` - пользователи
- `builds` - сборки ПК. Одна строка = одна сборка; комплектующие хранятся
  в колонках-ссылках `cpu_id`, `gpu_id`, `motherboard_id`, `ram_id`,
  `storage_id`, `psu_id`, `case_id`, `air_cooler_id`, `aio_cooler_id`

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
- `users` → `builds` (1:N) с CASCADE
- `builds` → таблицы каталога (FK на каждое выбранное комплектующее,
  `ON DELETE SET NULL`)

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

После развёртывания схемы загрузить начальные данные каталога:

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
  - Параметры: `search`, `sort_by`, `order` + поля фильтров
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
- ✅ 11 таблиц (требовалось 7+)
- ✅ Связи 1:N и внешние ключи сборки на позиции каталога
- ✅ PK, FK, UNIQUE, NOT NULL, CHECK
- ✅ Каскадное удаление
- ✅ Нормализация
- ✅ Индексы
- ✅ Начальные данные

### Кейс 4: ORM (100%)
- ✅ SQLAlchemy декларативные модели
- ✅ Mapped, mapped_column
- ✅ relationships, FK
- ✅ Session через Depends
- ✅ CRUD через repositories
- ✅ Условия, сортировка, limit/offset
- ✅ commit()/rollback()
- ✅ Пакетная загрузка связанных данных (без N+1)
- ✅ Разделение ORM и Pydantic
- ✅ Защита от SQL-инъекций

### Кейс 5: Архитектура (100%)
- ✅ Слои: routes → services → repositories → models
- ✅ Session через Depends
- ✅ Конфиг в .env
- ✅ Обработка исключений
- ✅ 15 автотестов (требовалось 5+)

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

15 автоматических тестов:
- Health check
- Регистрация (успех, дубликат email, несовпадение паролей)
- Вход (успех, неверный пароль)
- CRUD сборок (create, read, update, delete)
- Сборка с комплектующими (создание, замена, уникальность)
- Доступ сборки только у владельца (403 для чужого пользователя)
- Проверка авторизации

Все тесты проверяют реальное сохранение в БД (SQLite для тестов).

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
