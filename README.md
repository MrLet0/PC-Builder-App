# PC Builder App

Мобильное приложение для сборки ПК с проверкой совместимости комплектующих.

## 📚 Документация

| Документ | О чём |
|---|---|
| [`docs/КАК_РАБОТАЕТ_ПРОЕКТ.md`](docs/КАК_РАБОТАЕТ_ПРОЕКТ.md) | Подробный разбор устройства: каждый слой, каждый экран, сквозные сценарии, вопросы на защите |
| [`docs/Требования_мобильное_приложение_полный_чеклист.md`](docs/Требования_мобильное_приложение_полный_чеклист.md) | Чеклист требований к проекту |
| [`backend/README.md`](backend/README.md) | Детали backend: эндпоинты, схема БД, тесты |
| Swagger UI | `http://127.0.0.1:8000/docs` после запуска сервера |

## 🎯 Описание проекта

Учебный проект полнофункционального приложения для:
- Выбора комплектующих из каталога
- Визуализации сборки ПК
- Проверки совместимости компонентов
- Сохранения сборок (требуется авторизация)

## 🏗️ Архитектура

### Backend (FastAPI + PostgreSQL)
- **Язык:** Python 3.12+
- **Фреймворк:** FastAPI
- **БД:** PostgreSQL 18
- **ORM:** SQLAlchemy 2.0
- **Авторизация:** JWT (python-jose + pwdlib/Argon2id)

### Frontend (Kivy + KivyMD)
- **Язык:** Python 3.12+
- **UI:** KivyMD Material Design
- **Визуализация:** Kivy Canvas

## 📋 Выполненные требования

### ✅ Кейс 1: Финальный пользовательский интерфейс (100%)
- Все экраны реализованы (Обзор, Сборка, Настройки, Авторизация, Каталог, Фильтры, Мои сборки)
- CRUD операции
- Сохранение сборок в аккаунт и раздел «Мои сборки» в настройках
- Серверный поиск, фильтрация, сортировка
- Валидация форм
- Состояния загрузки/ошибок
- Подключение к реальному API
- Единый Material Design стиль
- 2D визуализация ПК с Canvas
- Цветовая индикация совместимости
- Слайдер с деталями проверки

### ✅ Кейс 2: API (100%)
- Версионирование `/api/v1/`
- Отдельные Pydantic схемы (create/update/response)
- Валидация данных
- HTTP коды: 200, 201, 204, 401, 403, 404, 409, 422
- Обработка ошибок без раскрытия исключений ★
- Swagger документация

### ✅ Кейс 3: PostgreSQL (100%)
- **12 таблиц** (требовалось 7+)
- Две связи 1:N: `users` → `builds`, `builds` → `build_components`
- Связь N:M через промежуточную таблицу `build_components`
- PK, FK, UNIQUE, NOT NULL, CHECK
- Правила удаления CASCADE / SET NULL
- Нормализация
- Индексы под фильтры и соединения
- Начальные данные
- Миграции Alembic (начальная + две последующие)

### ✅ Кейс 4: ORM (100%)
- Декларативные модели (Base, Mapped, mapped_column)
- Relationships и FK
- Слои: repositories → services
- CRUD операции
- Условия, сортировка, limit/offset ★
- commit()/rollback() ★
- selectinload() для загрузки связей (без N+1) ★
- Разделение ORM и Pydantic ★
- Защита от SQL-инъекций ★

### ✅ Кейс 5: Архитектура (100%)
- Полное разделение слоёв:
  - `routes` → `services` → `repositories` → `models`
- Session через Depends
- Конфиг из .env
- Обработка исключений
- Логирование
- **21 автотест** (требовалось 5+), запуск на PostgreSQL
- Проверка сохранения в PostgreSQL
- README с инструкциями

### ✅ Кейс 6: Безопасность (дополнительный, 100%)
- Регистрация и авторизация
- Валидация email/пароля
- Проверка уникальности + UNIQUE в БД
- Хеширование паролей (Argon2id через pwdlib)
- JWT токены с ограниченным сроком
- Authorization: Bearer
- Защищённые endpoints (401, 403)
- Проверка принадлежности записей
- .env + .env.example
- Секреты не в коде

## 🚀 Быстрый старт

### Требования
- Python 3.12+
- PostgreSQL 18
- pip

### 1. Установка зависимостей

```bash
python -m venv .venv
source .venv/bin/activate  # На Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Настройка базы данных

```bash
# Создайте базу данных в PostgreSQL
createdb catalog

# Скопируйте .env.example в .env и настройте параметры
cp .env.example .env
# Отредактируйте .env (укажите пароль БД)
```

### 2.1. Применение миграций и начальных данных

Схема создаётся только через Alembic — вручную таблицы создавать не нужно.

```bash
cd backend
python -m alembic upgrade head          # применить все миграции
python -m alembic current               # проверить: a38776b55e4a (head)
```

Залить начальные данные каталога рекомендуемым скриптом из корня проекта —
он очищает таблицы каталога и применяет `data/db/catalog_seed.sql` целиком
(`INSERT` базовых полей + `UPDATE` уточнений, цен и путей к фото), поэтому
повторный запуск не плодит дубликаты. Цены в сиде ориентировочные:
служат для приблизительного расчёта итога сборки, а не для актуальной розницы.

```bash
python tools/apply_seed.py
python tools/check_seed.py   # проверка заполненности полей, цен и фото
```

Альтернатива напрямую через `psql` (только на чистую БД — INSERT'ы не
идемпотентны):

```bash
psql -h 127.0.0.1 -U postgres -d catalog -f ../data/db/catalog_seed.sql
```

### 2.2. Пересоздание БД с нуля

Удалить и создать базу (подключение идёт к служебной `postgres`):

```bash
psql -h 127.0.0.1 -U postgres -d postgres -c "DROP DATABASE IF EXISTS catalog WITH (FORCE);"
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE catalog;"
```

Затем повторить шаг 2.1. `WITH (FORCE)` закрывает активные подключения —
без него дроп упадёт, если запущен uvicorn или открыт клиент БД.

Пользователи сидом не создаются: после пересоздания нужно зарегистрироваться
заново. Старый токен в `frontend/data/auth.json` приложение отбросит само —
при старте он сверяется с сервером и при 401 очищается.

### 3. Запуск Backend

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

API: http://127.0.0.1:8000  
Swagger: http://127.0.0.1:8000/docs

### 4. Запуск Frontend

В новом терминале:

```bash
source .venv/bin/activate
python frontend/main.py
```

### 5. Запуск тестов

```bash
cd backend
./run_tests.sh          # Linux/macOS
python -m pytest tests/ -q   # Windows
```

## 📁 Структура проекта

```
PC-Builder-App/
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   │   ├── dependencies.py
│   │   │   └── routes/
│   │   │       ├── auth.py
│   │   │       ├── builds.py
│   │   │       ├── catalog.py
│   │   │       └── compatibility.py
│   │   ├── core/             # Конфигурация
│   │   ├── db/               # База данных
│   │   ├── models/           # ORM модели (12 таблиц)
│   │   ├── repositories/     # Слой работы с БД
│   │   ├── schemas/          # Pydantic схемы
│   │   ├── services/         # Бизнес-логика
│   │   ├── utils/            # Утилиты (security, logging)
│   │   └── main.py
│   ├── tests/                # Автотесты
│   ├── migrations/           # Миграции Alembic
│   ├── run_tests.sh
│   └── README.md
├── frontend/
│   ├── screens/
│   │   ├── overview/         # Визуализация + проверка
│   │   ├── build/            # Выбор комплектующих
│   │   ├── catalog/          # Каталог с поиском
│   │   ├── filters/          # Фильтры каталога
│   │   ├── my_builds/        # Сохранённые сборки
│   │   ├── settings/         # Настройки + профиль
│   │   └── login/            # Авторизация
│   ├── api_client.py         # HTTP клиент
│   ├── auth_store.py         # Хранение токена
│   ├── settings_store.py     # Хранение настроек темы
│   ├── md_patches.py         # Патч отрисовки ripple
│   └── main.py
├── data/
│   ├── assets/               # Фото комплектующих
│   └── db/catalog_seed.sql   # Начальные данные каталога
├── docs/                     # Требования, зависимости APK, описание архитектуры
├── tools/                    # Скрипт подбора фото комплектующих
├── .env                      # Конфигурация (не в git)
├── .env.example              # Шаблон конфигурации
├── buildozer.spec            # Конфигурация сборки APK
├── requirements.txt
└── README.md
```

## 🗄️ База данных

### Таблицы (12 штук)

**Пользователи и сборки:**
- `users` - пользователи (email, username, password_hash)
- `builds` - сборки ПК (name, description, owner_id)
- `build_components` - комплектующие сборки (build_id, component_type,
  component_id, created_at); N:M между сборками и каталогом, UNIQUE
  (build_id, component_type), CHECK на допустимые типы

**Каталог комплектующих (9 таблиц):**
- `cpu` - процессоры (socket, cores, TDP, memory_type)
- `gpu` - видеокарты (VRAM, PCIe, TDP, length)
- `motherboard` - материнские платы (socket, chipset, RAM type, form factor)
- `ram` - оперативная память (type, capacity, speed)
- `storage` - накопители (type, interface, capacity, speed)
- `psu` - блоки питания (wattage, efficiency, modular)
- `pc_case` - корпуса (form factors, max GPU length, cooler height)
- `air_cooler` - воздушные кулеры (sockets, height, TDP)
- `aio_cooler` - жидкостные СВО (sockets, radiator size, TDP)

### Связи
- `users` → `builds` (1:N, CASCADE)
- `builds` → `build_components` (1:N, CASCADE)
- `build_components` → таблицы каталога (полиморфная ссылка `component_id`
  по `component_type`, целостность через CHECK и проверку в сервисе)

## 🔐 API Endpoints

### Авторизация
- `POST /api/v1/auth/register` - регистрация
- `POST /api/v1/auth/login` - вход
- `GET /api/v1/auth/me` - профиль по токену (требуется Bearer token)

### Сборки (требуется Bearer token)
- `GET /api/v1/builds` - список сборок пользователя
- `POST /api/v1/builds` - создать сборку
- `GET /api/v1/builds/{id}` - получить сборку
- `PUT /api/v1/builds/{id}` - обновить сборку
- `DELETE /api/v1/builds/{id}` - удалить сборку

### Каталог
- `GET /api/v1/catalog/{category}` - список комплектующих
  - Параметры: `search`, `sort_by`, `order` + любые поля фильтров из `/catalog/{category}/filters`
  - Категории: `cpus`, `gpus`, `motherboards`, `ram`, `storage`, `psus`, `cases`, `air-coolers`, `aio-coolers`
- `GET /api/v1/catalog/{category}/filters` - доступные фильтры и их значения

### Совместимость
- `POST /api/v1/compatibility/check` - проверка совместимости
  - Возвращает статус: `compatible` 🟢, `warning` 🟡, `incompatible` 🔴

### Система
- `GET /api/v1/health` - статус API
- `GET /api/v1/health/db` - статус БД

## 🔧 Проверка совместимости

Движок анализирует:
- ✅ CPU ↔ плата (сокет, архитектура, тип памяти, разгон)
- ✅ RAM ↔ плата и CPU (тип DDR, число модулей, объём, частота, каналы)
- ✅ GPU ↔ плата / корпус / БП (слот PCIe x16, длина, разъём питания, мощность)
- ✅ Охлаждение ↔ CPU / корпус (сокет крепления, TDP, высота, радиатор СЖО)
- ✅ БП ↔ сборка (суммарное потребление, запас 25%, разъёмы, форм-фактор)
- ✅ Корпус ↔ плата (форм-фактор, USB-C передней панели)
- ✅ Накопитель ↔ плата / корпус (M.2, SATA, поколение PCIe, отсеки)
- ✅ Сборка целиком (обязательные компоненты, вывод изображения, дисбаланс CPU/GPU)

**Статусы:**
- 🟢 `compatible` - полная совместимость
- 🟡 `warning` - работает, но есть ограничения (например, RAM на пониженной частоте)
- 🔴 `incompatible` - ПК не запустится

## 🧪 Тесты

21 автотест покрывает:
- Health check API
- Регистрация (успех, дубликат, несовпадение паролей)
- Вход (успех, неверный пароль)
- CRUD сборок (create, read, update, delete)
- Комплектующие сборки (N:M, уникальность типа, CHECK в БД)
- Пагинацию сборок и каталога, поиск и сортировку каталога
- Unauthorized доступ

Все тесты проверяют реальное сохранение в БД.

## 🎨 Функции приложения

### Экран «Обзор»
- 2D визуализация корпуса ПК (Canvas)
- Линии от центра к каждому компоненту
- Кнопка «Проверить совместимость»
- Цветовая индикация (красный/жёлтый/зелёный)
- Раскрывающийся список проблем

### Экран «Сборка»
- 8 категорий комплектующих (процессор, видеокарта, материнская плата,
  память, накопитель, блок питания, корпус, охлаждение)
- Выбор через каталог
- Отображение выбранных компонентов
- Сохранение в аккаунт и отправка текста сборки

### Экран «Каталог»
- Поиск по названию и производителю
- Сортировка (цена, название, производитель)
- Постраничная загрузка по 20 позиций с кнопкой «Показать ещё»
- Фильтрация по характеристикам

### Экран «Настройки»
- Переключение темы (светлая/тёмная)
- 6 цветовых палитр Material UI
- Профиль пользователя
- Вход/регистрация
- Выход из аккаунта

### Экран «Мои сборки»
- Список сохранённых сборок
- Загрузка сборки на экран «Сборка»
- Удаление сборки (подтверждение вторым нажатием)

### Экран «Авторизация»
- Регистрация нового пользователя
- Вход в существующий аккаунт
- Валидация форм
- Отображение ошибок

## 📝 Технологии

**Backend:**
- FastAPI 0.104+
- SQLAlchemy 2.0+ (sync, `Mapped`/`mapped_column`)
- Pydantic 2.5+ / pydantic-settings
- PostgreSQL 18 + psycopg 3
- Alembic (миграции)
- python-jose (JWT)
- pwdlib (Argon2id)
- pytest + httpx (тесты)

**Frontend:**
- Kivy 2.2+
- KivyMD 2.0+ (Material Design)
- requests (HTTP клиент)

## 🔒 Безопасность

- JWT токены с истечением (7 дней по умолчанию)
- Хеширование паролей Argon2id (pwdlib)
- Валидация email через email-validator
- SQL-инъекции невозможны (ORM с параметрами)
- Секреты в .env (не в git)
- UNIQUE constraints в БД
- 401/403 без раскрытия деталей

## 🧭 Swagger и OpenAPI

После запуска backend:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## 🐛 Troubleshooting

### Backend не запускается
```bash
# Проверьте что PostgreSQL запущен
pg_isready -h 127.0.0.1 -p 5432

# Проверьте подключение
psql -h 127.0.0.1 -U postgres -d catalog

# Проверьте .env файл
cat .env
```

### Frontend не подключается к API
```bash
# Убедитесь что backend запущен
curl http://127.0.0.1:8000/api/v1/health

# Проверьте логи backend в терминале
```

### Тесты падают
```bash
# Установите pytest
pip install pytest

# Запустите из backend/
cd backend
python -m pytest tests/ -v
```

### `password authentication failed` при верном пароле
Особенность psycopg 3.3.x: SQLAlchemy добавляет к соединению параметр
`context=`, из-за чего пароль из URL-строки не принимается. В проекте это уже
учтено — параметры передаются через `connect_args` (`config.database_connect_args`).
Если добавляете новое подключение, делайте так же, а не через URL.

### `database "catalog" is being accessed by other users`
Остановите uvicorn / закройте клиент БД либо дропайте с `WITH (FORCE)`:
```sql
DROP DATABASE IF EXISTS catalog WITH (FORCE);
```

### `UnicodeDecodeError` при запуске Alembic
В `backend/alembic.ini` нельзя писать кириллицу: configparser читает файл в
cp1252. Комментарии — латиницей, URL БД — в `.env`.

## 📄 Лицензия

Учебный проект для демонстрации навыков разработки.

## 👤 Автор

MrLeto

---

**Статус проекта:** ✅ Полностью функционален  
**Срок сдачи:** до 17 ноября  
**Выполнено:** 100% всех требований (5 обязательных + 1 дополнительный кейс)
