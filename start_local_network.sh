#!/usr/bin/env bash
# =============================================================================
# PC Builder — Автозапуск для локальной сети
# Запускает: PostgreSQL (Docker) → Миграции → Backend (0.0.0.0:8000) → Frontend
# =============================================================================

set -euo pipefail

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_ROOT="/Users/mrleto/Documents/GitHub/PC-Builder-App"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
VENV_PYTHON="$PROJECT_ROOT/.venv/bin/python"

# PID файлы для очистки при выходе
BACKEND_PID=""
FRONTEND_PID=""
DOCKER_STARTED=false

# -----------------------------------------------------------------------------
# Утилиты
# -----------------------------------------------------------------------------
log() { echo -e "${GREEN}[✓]${NC} $*"; }
warn() { echo -e "${YELLOW}[!]${NC} $*"; }
error() { echo -e "${RED}[✗]${NC} $*"; }
info() { echo -e "${BLUE}[i]${NC} $*"; }

cleanup() {
    echo
    info "Остановка сервисов..."
    [[ -n "$BACKEND_PID" ]] && kill "$BACKEND_PID" 2>/dev/null && log "Backend остановлен (PID: $BACKEND_PID)"
    [[ -n "$FRONTEND_PID" ]] && kill "$FRONTEND_PID" 2>/dev/null && log "Frontend остановлен (PID: $FRONTEND_PID)"
    if [[ "$DOCKER_STARTED" == "true" ]]; then
        docker stop pcbuilder-db >/dev/null 2>&1 && log "PostgreSQL контейнер остановлен"
    fi
    exit 0
}
trap cleanup INT TERM EXIT

# -----------------------------------------------------------------------------
# 1. Определение локального IP
# -----------------------------------------------------------------------------
detect_local_ip() {
    local ip
    # macOS: en0 (Wi-Fi) или en1 (Ethernet)
    ip=$(ifconfig | grep -E "inet (192\.168|10\.|172\.(1[6-9]|2[0-9]|3[0-1]))" | head -1 | awk '{print $2}')
    if [[ -z "$ip" ]]; then
        ip=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
    fi
    echo "$ip"
}

LOCAL_IP=$(detect_local_ip)
if [[ -z "$LOCAL_IP" ]]; then
    error "Не удалось определить локальный IP. Проверьте подключение к Wi-Fi."
    exit 1
fi
log "Локальный IP: $LOCAL_IP"

# -----------------------------------------------------------------------------
# 2. PostgreSQL в Docker
# -----------------------------------------------------------------------------
start_postgres() {
    if docker ps --format '{{.Names}}' | grep -q '^pcbuilder-db$'; then
        log "PostgreSQL контейнер уже запущен"
        return 0
    fi

    if docker ps -a --format '{{.Names}}' | grep -q '^pcbuilder-db$'; then
        log "Запуск существующего контейнера pcbuilder-db..."
        docker start pcbuilder-db >/dev/null
    else
        log "Создание и запуск PostgreSQL контейнера..."
        docker run -d --name pcbuilder-db \
            -e POSTGRES_DB=catalog \
            -e POSTGRES_USER=postgres \
            -e POSTGRES_PASSWORD=admin \
            -p 5432:5432 \
            -v pgdata:/var/lib/postgresql/data \
            postgres:16 >/dev/null
        DOCKER_STARTED=true
    fi

    # Ждём готовности PostgreSQL
    info "Ожидание готовности PostgreSQL..."
    for i in {1..30}; do
        if docker exec pcbuilder-db pg_isready -U postgres -d catalog >/dev/null 2>&1; then
            log "PostgreSQL готов"
            return 0
        fi
        sleep 1
    done
    error "PostgreSQL не запустился за 30 секунд"
    exit 1
}

# -----------------------------------------------------------------------------
# 3. Миграции Alembic
# -----------------------------------------------------------------------------
run_migrations() {
    log "Применение миграций Alembic..."
    cd "$BACKEND_DIR"
    if $VENV_PYTHON -m alembic upgrade head 2>&1 | grep -q "already exists"; then
        warn "Таблицы уже существуют — штампуем текущую версию"
        $VENV_PYTHON -m alembic stamp head
    fi
    log "Миграции применены"
}

# -----------------------------------------------------------------------------
# 3.5. Сид-данные каталога (только при первом запуске)
# -----------------------------------------------------------------------------
run_seed_if_empty() {
    # Проверяем, есть ли данные в каталоге
    local cpu_count
    cpu_count=$(PGPASSWORD=admin psql -h 127.0.0.1 -U postgres -d catalog -t -c "SELECT count(*) FROM cpu;" 2>/dev/null | xargs)
    
    if [[ -z "$cpu_count" || "$cpu_count" -eq 0 ]]; then
        log "Каталог пуст — загружаем сид-данные..."
        PGPASSWORD=admin psql -h 127.0.0.1 -U postgres -d catalog -f "$PROJECT_ROOT/data/db/catalog_seed_merged.sql" >/dev/null
        local new_count
        new_count=$(PGPASSWORD=admin psql -h 127.0.0.1 -U postgres -d catalog -t -c "SELECT count(*) FROM cpu;" 2>/dev/null | xargs)
        log "Каталог загружен: $new_count CPU, $(PGPASSWORD=admin psql -h 127.0.0.1 -U postgres -d catalog -t -c 'SELECT count(*) FROM gpu;' 2>/dev/null | xargs) GPU, $(PGPASSWORD=admin psql -h 127.0.0.1 -U postgres -d catalog -t -c 'SELECT count(*) FROM motherboard;' 2>/dev/null | xargs) MB"
    else
        log "Каталог уже содержит данные ($cpu_count CPU) — сид пропущен"
    fi
}

# -----------------------------------------------------------------------------
# 4. Backend на 0.0.0.0:8000
# -----------------------------------------------------------------------------
start_backend() {
    log "Запуск Backend на 0.0.0.0:8000..."
    cd "$BACKEND_DIR"
    nohup $VENV_PYTHON -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > "$BACKEND_DIR/uvicorn.log" 2>&1 &
    BACKEND_PID=$!

    # Ждём готовности API
    info "Ожидание готовности Backend..."
    for i in {1..20}; do
        if curl -sf "http://127.0.0.1:8000/api/v1/health" >/dev/null 2>&1; then
            log "Backend готов (PID: $BACKEND_PID)"
            return 0
        fi
        sleep 1
    done
    error "Backend не запустился за 20 секунд"
    cat "$BACKEND_DIR/uvicorn.log"
    exit 1
}

# -----------------------------------------------------------------------------
# 5. Обновление конфигурации Frontend
# -----------------------------------------------------------------------------
update_frontend_config() {
    log "Обновление конфигурации Frontend (IP: $LOCAL_IP)..."
    
    # api_client.py
    local api_client="$FRONTEND_DIR/api_client.py"
    if grep -q 'base_url: str = "http://127.0.0.1:8000/api/v1"' "$api_client"; then
        sed -i.bak "s|base_url: str = \"http://127.0.0.1:8000/api/v1\"|base_url: str = \"http://$LOCAL_IP:8000/api/v1\"|" "$api_client"
        log "api_client.py обновлён (IP: $LOCAL_IP)"
    elif grep -q "base_url: str = \"http://$LOCAL_IP:8000/api/v1\"" "$api_client"; then
        log "api_client.py уже настроен на $LOCAL_IP"
    else
        warn "Нестандартный формат base_url в api_client.py — проверьте вручную"
    fi
}

# -----------------------------------------------------------------------------
# 6. Frontend
# -----------------------------------------------------------------------------
start_frontend() {
    log "Запуск Frontend..."
    cd "$FRONTEND_DIR"
    nohup $VENV_PYTHON main.py > "$FRONTEND_DIR/frontend.log" 2>&1 &
    FRONTEND_PID=$!
    log "Frontend запущен (PID: $FRONTEND_PID)"
}

# -----------------------------------------------------------------------------
# 7. Итоговая информация
# -----------------------------------------------------------------------------
print_summary() {
    echo
    echo "=========================================================================="
    echo -e "${GREEN}✓ PC Builder запущен в локальной сети!${NC}"
    echo "=========================================================================="
    echo
    echo -e "${BLUE}Backend API:${NC}     http://$LOCAL_IP:8000"
    echo -e "${BLUE}API Health:${NC}      http://$LOCAL_IP:8000/api/v1/health"
    echo -e "${BLUE}Swagger Docs:${NC}    http://$LOCAL_IP:8000/docs"
    echo -e "${BLUE}Media (картинки):${NC} http://$LOCAL_IP:8000/media/"
    echo
    echo -e "${BLUE}Frontend:${NC}        Запущен на этом компьютере (окно Kivy)"
    echo
    echo -e "${YELLOW}Для телефона:${NC}"
    echo "  1. Подключите телефон к той же Wi-Fi сети"
    echo "  2. В приложении API будет обращаться к http://$LOCAL_IP:8000"
    echo "  3. Картинки будут грузиться с http://$LOCAL_IP:8000/media/"
    echo
    echo -e "${YELLOW}Логи:${NC}"
    echo "  Backend:  $BACKEND_DIR/uvicorn.log"
    echo "  Frontend: $FRONTEND_DIR/frontend.log"
    echo
    echo -e "${YELLOW}Остановка:${NC} Ctrl+C в этом терминале"
    echo "=========================================================================="
}

# -----------------------------------------------------------------------------
# MAIN
# -----------------------------------------------------------------------------
main() {
    echo "=========================================================================="
    echo -e "${BLUE}PC Builder — Автозапуск для локальной сети${NC}"
    echo "=========================================================================="
    echo

    start_postgres
    run_migrations
    run_seed_if_empty
    start_backend
    update_frontend_config
    start_frontend
    print_summary

    # Держим скрипт живым
    wait $BACKEND_PID $FRONTEND_PID
}

main "$@"