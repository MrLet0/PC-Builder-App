"""Персистентное хранение пользовательских настроек (тема, палитра).

ОДИН источник истины: frontend/data/app_settings.json
На Android: /data/data/ru.pcbuilder.app/files/app/data/app_settings.json
На macOS:   ~/Library/Application Support/pcbuilder/app_settings.json (только если
            внутренний путь не найден — legacy-данные старой версии).
"""

import json
from pathlib import Path

_STORE_FILENAME = "app_settings.json"

# Кэшируем определённый путь (определяется один раз при первом вызове)
_resolved_path: Path = None
_resolved = False


def _app_settings_path() -> Path:
    """Внутренний путь настроек (внутри кода приложения)."""
    return Path(__file__).resolve().parent / "data" / _STORE_FILENAME


def _fallback_settings_path() -> Path:
    """Kivy user_data_dir — legacy-путь старых версий приложения."""
    try:
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if app is not None:
            return Path(app.user_data_dir) / _STORE_FILENAME
    except Exception:
        pass
    return Path(__file__).resolve().parent / _STORE_FILENAME


DEFAULTS = {
    "theme_style": "Dark",
    "primary_palette": "Blue",
}


def _resolve_path() -> Path:
    """Определяет путь настроек один раз и запоминает.

    Приоритет:
    1. Внутренний путь (внутри кода приложения) — всегда используется
    2. Legacy-файл в user_data_dir — используется ТОЛЬКО для миграции,
       после чего данные копируются во внутренний путь.
    """
    global _resolved_path, _resolved
    if _resolved:
        return _resolved_path

    app_path = _app_settings_path()
    fallback_path = _fallback_settings_path()

    # Если legacy-файл существует — копируем его во внутренний путь
    # (так пользовательские настройки переедут на правильное место)
    if fallback_path.exists() and not app_path.exists():
        try:
            app_path.parent.mkdir(parents=True, exist_ok=True)
            app_path.write_text(fallback_path.read_text(encoding="utf-8"), encoding="utf-8")
            _resolved_path = app_path
        except OSError:
            _resolved_path = fallback_path
    else:
        # Внутренний путь — приоритет всегда
        app_path.parent.mkdir(parents=True, exist_ok=True)
        _resolved_path = app_path

    _resolved = True
    return _resolved_path


def load_settings() -> dict:
    """Загружает сохранённые настройки, дополняя дефолтными значениями."""
    path = _resolve_path()
    settings = dict(DEFAULTS)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                saved = json.load(f)
            settings.update(saved)
        except (json.JSONDecodeError, OSError):
            pass
    return settings


def save_setting(key: str, value: str) -> None:
    """Сохраняет одно значение настройки в файл."""
    path = _resolve_path()
    settings = load_settings()
    settings[key] = value
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except OSError:
        pass

