# PC Builder App

Мобильное приложение для сборки ПК с проверкой совместимости комплектующих.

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
- Все экраны реализованы (Overview, Build, Settings, Login, Catalog)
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
- **11 таблиц** (требовалось 7+)
- Связи 1:N (users → builds)
- Ссылки builds → таблицы каталога (по одному id на тип комплектующего)
- PK, FK, UNIQUE, NOT NULL, CHECK
- Правила удаления CASCADE/RESTRICT
- Нормализация
- Индексы
- Начальные данные
- Миграции Alembic

### ✅ Кейс 4: ORM (100%)
- Декларативные модели (Base, Mapped, mapped_column)
- Relationships и FK
- Слои: repositories → services
- CRUD операции
- Условия, сортировка, limit/offset ★
- commit()/rollback() ★
- Пакетная загрузка связанных данных (без N+1) ★
- Разделение ORM и Pydantic ★
- Защита от SQL-инъекций ★

### ✅ Кейс 5: Архитектура (100%)
- Полное разделение слоёв:
  - `routes` → `services` → `repositories` → `models`
- Session через Depends
- Конфиг из .env
- Обработка исключений
- Логирование
- **15 автотестов** (требовалось 5+)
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
python -m venv .mac-venv
source .mac-venv/bin/activate  # На Windows: .mac-venv\Scripts\activate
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
source .mac-venv/bin/activate
python frontend/main.py
```

### 5. Запуск тестов

```bash
cd backend
./run_tests.sh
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
│   ├── run_tests.sh
│   └── README.md
├── frontend/
│   ├── screens/
│   │   ├── overview/         # Визуализация + проверка
│   │   ├── build/            # Выбор комплектующих
│   │   ├── catalog/          # Каталог с поиском
│   │   ├── settings/         # Настройки + профиль
│   │   └── login/            # Авторизация
│   ├── api_client.py         # HTTP клиент
│   └── main.py
├── data/                     # SQL данные
├── .env                      # Конфигурация (не в git)
├── .env.example              # Шаблон конфигурации
├── requirements.txt
└── README.md
```

## 🗄️ База данных

### Таблицы (11 штук)

**Пользователи и сборки:**
- `users` - пользователи (email, username, password_hash)
- `builds` - сборки ПК (name, description, owner_id + id комплектующих:
  cpu_id, gpu_id, motherboard_id, ram_id, storage_id, psu_id, case_id,
  air_cooler_id, aio_cooler_id)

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
- `builds` → таблицы каталога (FK на каждое комплектующее, `ON DELETE SET NULL`)

## 🔐 API Endpoints

### Авторизация
- `POST /api/v1/auth/register` - регистрация
- `POST /api/v1/auth/login` - вход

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
- ✅ CPU ↔ Motherboard (socket, тип памяти)
- ✅ RAM ↔ Motherboard (тип DDR, частота)
- ✅ GPU ↔ Case (длина видеокарты)
- ✅ Cooling ↔ CPU (поддержка сокета, TDP)
- ✅ PSU (мощность для всей системы)
- ✅ Case ↔ Motherboard (форм-фактор)
- ✅ Storage (совместимость интерфейсов)

**Статусы:**
- 🟢 `compatible` - полная совместимость
- 🟡 `warning` - работает, но есть ограничения (например, RAM на пониженной частоте)
- 🔴 `incompatible` - ПК не запустится

## 🧪 Тесты

12 автотестов покрывают:
- Health check API
- Регистрация (успех, дубликат, несовпадение паролей)
- Вход (успех, неверный пароль)
- CRUD сборок (create, read, update, delete)
- Unauthorized доступ

Все тесты проверяют реальное сохранение в БД.

## 🎨 Функции приложения

### Overview Screen
- 2D визуализация корпуса ПК (Canvas)
- Линии от центра к каждому компоненту
- Кнопка "Проверить совместимость"
- Цветовая индикация (красный/жёлтый/зелёный)
- Слайдер с подробностями проблем

### Build Screen
- 8 категорий комплектующих (CPU, GPU, Motherboard, RAM, Storage, PSU, Case, Cooling)
- Выбор через каталог
- Отображение выбранных компонентов

### Catalog Screen
- Поиск по названию и производителю
- Сортировка (цена, название, производитель)
- Все товары категории загружаются сразу, без пагинации
- Фильтрация

### Settings Screen
- Переключение темы (светлая/тёмная)
- 6 цветовых палитр Material UI
- Профиль пользователя
- Вход/регистрация
- Выход из аккаунта

### Login Screen
- Регистрация нового пользователя
- Вход в существующий аккаунт
- Валидация форм
- Отображение ошибок

## 📝 Технологии

**Backend:**
- FastAPI 0.104+
- SQLAlchemy 2.0+ (async)
- Pydantic 2.5+
- PostgreSQL 18
- Alembic (миграции)
- python-jose (JWT)
- pwdlib (Argon2id)
- pytest (тесты)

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

## 📚 API Документация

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
cd backend && pytest tests/ -v
```

## 📄 Лицензия

Учебный проект для демонстрации навыков разработки.

## 👤 Автор

MrLeto

---

**Статус проекта:** ✅ Полностью функционален  
**Срок сдачи:** до 17 ноября  
**Выполнено:** 100% всех требований (5 обязательных + 1 дополнительный кейс)
