"""Локальное хранение сессии пользователя (JWT-токен + профиль).

Позволяет не входить заново после перезапуска приложения.

ОДИН источник истины: frontend/data/auth.json
На Android: /data/data/ru.pcbuilder.app/files/app/data/auth.json
"""

import json
from pathlib import Path

_STORE_FILENAME = "auth.json"

# Кэшируем определённый путь (определяется один раз при первом вызове)
_resolved_path: Path = None
_resolved = False


def _app_auth_path() -> Path:
    """Внутренний путь сессии (внутри кода приложения)."""
    return Path(__file__).resolve().parent / "data" / _STORE_FILENAME


def _fallback_auth_path() -> Path:
    """Kivy user_data_dir — путь для сборок, где код недоступен на запись."""
    try:
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if app is not None:
            return Path(app.user_data_dir) / _STORE_FILENAME
    except Exception:
        pass
    return Path(__file__).resolve().parent / _STORE_FILENAME


def _resolve_path() -> Path:
    """Определяет путь сессии один раз и запоминает.

    Приоритет:
    1. Внутренний путь (внутри кода приложения) — если он записан или доступен.
    2. user_data_dir — используется для миграции и в сборках без доступа на
       запись к коду приложения.
    """
    global _resolved_path, _resolved
    if _resolved:
        return _resolved_path

    app_path = _app_auth_path()
    fallback_path = _fallback_auth_path()

    if fallback_path.exists() and not app_path.exists():
        _resolved_path = fallback_path
    else:
        try:
            app_path.parent.mkdir(parents=True, exist_ok=True)
            _resolved_path = app_path
        except OSError:
            _resolved_path = fallback_path

    _resolved = True
    return _resolved_path


def load_auth() -> dict:
    """Возвращает сохранённую сессию: {token, email, username, full_name}."""
    path = _resolve_path()
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def save_auth(token: str, email: str = None, username: str = None,
              full_name: str = None) -> None:
    """Сохраняет токен и (опционально) профиль пользователя."""
    path = _resolve_path()
    data = {"token": token}
    if email is not None:
        data["email"] = email
    if username is not None:
        data["username"] = username
    if full_name is not None:
        data["full_name"] = full_name
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def clear_auth() -> None:
    """Удаляет сохранённую сессию (при выходе из аккаунта)."""
    path = _resolve_path()
    try:
        if path.exists():
            path.unlink()
    except OSError:
        pass
