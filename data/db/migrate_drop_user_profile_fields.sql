-- Миграция: чистка схемы пользователей.
--
-- 1. Из таблицы users убираются unused-поля full_name и avatar_url:
--    профиль в приложении состоит только из email и username.
-- 2. Удаляются индексы ix_users_id и ix_builds_id — первичный ключ уже
--    даёт индекс по id, второй индекс по той же колонке только мешает.
--
-- Скрипт можно запускать повторно: IF EXISTS на всех шагах.

BEGIN;

ALTER TABLE users DROP COLUMN IF EXISTS full_name;
ALTER TABLE users DROP COLUMN IF EXISTS avatar_url;

DROP INDEX IF EXISTS ix_users_id;
DROP INDEX IF EXISTS ix_builds_id;

COMMIT;
