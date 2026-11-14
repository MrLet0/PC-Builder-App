-- Миграция: две таблицы (builds + build_components) -> одна таблица builds.
--
-- Комплектующие сборки теперь хранятся в самой таблице builds: по одной
-- колонке-ссылке на каждый тип из каталога. Промежуточная таблица
-- build_components больше не нужна.
--
-- Скрипт можно запускать повторно: колонки и индексы создаются через
-- IF NOT EXISTS, внешние ключи пересоздаются.

BEGIN;

-- 1. Добавляем ссылки на комплектующие в builds.
ALTER TABLE builds
    ADD COLUMN IF NOT EXISTS cpu_id          integer,
    ADD COLUMN IF NOT EXISTS gpu_id          integer,
    ADD COLUMN IF NOT EXISTS motherboard_id  integer,
    ADD COLUMN IF NOT EXISTS ram_id          integer,
    ADD COLUMN IF NOT EXISTS storage_id      integer,
    ADD COLUMN IF NOT EXISTS psu_id          integer,
    ADD COLUMN IF NOT EXISTS case_id         integer,
    ADD COLUMN IF NOT EXISTS air_cooler_id   integer,
    ADD COLUMN IF NOT EXISTS aio_cooler_id   integer;

-- 2. Переносим уже сохранённые связи из build_components.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'build_components'
    ) THEN
        UPDATE builds b
        SET cpu_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'cpu';

        UPDATE builds b
        SET gpu_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'gpu';

        UPDATE builds b
        SET motherboard_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'motherboard';

        UPDATE builds b
        SET ram_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'ram';

        UPDATE builds b
        SET storage_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'storage';

        UPDATE builds b
        SET psu_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'psu';

        UPDATE builds b
        SET case_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'case';

        UPDATE builds b
        SET air_cooler_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'air_cooler';

        UPDATE builds b
        SET aio_cooler_id = bc.component_id
        FROM build_components bc
        WHERE bc.build_id = b.id AND bc.component_type = 'aio_cooler';
    END IF;
END $$;

-- 3. Внешние ключи на таблицы каталога.
ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_cpu_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_cpu_id_fkey
    FOREIGN KEY (cpu_id) REFERENCES cpu(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_gpu_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_gpu_id_fkey
    FOREIGN KEY (gpu_id) REFERENCES gpu(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_motherboard_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_motherboard_id_fkey
    FOREIGN KEY (motherboard_id) REFERENCES motherboard(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_ram_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_ram_id_fkey
    FOREIGN KEY (ram_id) REFERENCES ram(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_storage_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_storage_id_fkey
    FOREIGN KEY (storage_id) REFERENCES storage(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_psu_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_psu_id_fkey
    FOREIGN KEY (psu_id) REFERENCES psu(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_case_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_case_id_fkey
    FOREIGN KEY (case_id) REFERENCES pc_case(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_air_cooler_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_air_cooler_id_fkey
    FOREIGN KEY (air_cooler_id) REFERENCES air_cooler(id) ON DELETE SET NULL;

ALTER TABLE builds DROP CONSTRAINT IF EXISTS builds_aio_cooler_id_fkey;
ALTER TABLE builds ADD CONSTRAINT builds_aio_cooler_id_fkey
    FOREIGN KEY (aio_cooler_id) REFERENCES aio_cooler(id) ON DELETE SET NULL;

-- 4. Индексы по ссылкам на комплектующие.
CREATE INDEX IF NOT EXISTS ix_builds_cpu_id         ON builds(cpu_id);
CREATE INDEX IF NOT EXISTS ix_builds_gpu_id         ON builds(gpu_id);
CREATE INDEX IF NOT EXISTS ix_builds_motherboard_id ON builds(motherboard_id);
CREATE INDEX IF NOT EXISTS ix_builds_ram_id         ON builds(ram_id);
CREATE INDEX IF NOT EXISTS ix_builds_storage_id     ON builds(storage_id);
CREATE INDEX IF NOT EXISTS ix_builds_psu_id         ON builds(psu_id);
CREATE INDEX IF NOT EXISTS ix_builds_case_id        ON builds(case_id);
CREATE INDEX IF NOT EXISTS ix_builds_air_cooler_id  ON builds(air_cooler_id);
CREATE INDEX IF NOT EXISTS ix_builds_aio_cooler_id  ON builds(aio_cooler_id);

-- 5. Промежуточная таблица больше не используется.
DROP TABLE IF EXISTS build_components;

COMMIT;
