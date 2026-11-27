import json
import requests
from typing import Any

from auth_store import load_auth, save_auth, clear_auth

# Таймаут запроса (подключение, чтение). Без него зависшее соединение на
# мобильной сети держит экран в состоянии «Загрузка каталога» бесконечно.
REQUEST_TIMEOUT = (5, 20)


class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000/api/v1"):
        self.base_url = base_url
        self.token: str | None = None
        self.user: dict | None = None
        # Выставляется, когда сервер ответил 401 (токен недействителен).
        self.session_expired = False

    def set_token(self, token: str):
        self.token = token
        self.session_expired = False

    def clear_token(self):
        self.token = None
        self.user = None

    def restore(self):
        """Восстанавливает токен и профиль из локального хранилища."""
        data = load_auth()
        token = data.get("token")
        if not token:
            return False
        self.token = token
        profile = {
            key: data[key]
            for key in ("email", "username")
            if data.get(key) is not None
        }
        self.user = profile or None
        return True

    def _persist_session(self):
        if not self.token:
            return
        profile = self.user or {}
        save_auth(
            token=self.token,
            email=profile.get("email"),
            username=profile.get("username"),
        )

    def _get_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _handle_unauthorized(self):
        """Сбрасывает локальную сессию, когда сервер ответил 401.

        Токен может быть просрочен или ссылаться на удалённого пользователя
        (например, база данных пересоздана). В этом случае клиент должен
        вернуться на экран авторизации.
        """
        self.clear_token()
        clear_auth()
        self.session_expired = True

    def _request(self, method: str, endpoint: str, **kwargs) -> dict[str, Any] | list | None:
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        try:
            kwargs.setdefault("timeout", REQUEST_TIMEOUT)
            response = requests.request(method, url, headers=headers, **kwargs)
            if response.status_code == 204:
                return None
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            status_code = getattr(e.response, "status_code", None)
            if status_code == 401 and self.token:
                self._handle_unauthorized()
            print(f"API Error: {e}")
            if e.response is not None:
                try:
                    print(f"Error detail: {e.response.json()}")
                except ValueError:
                    pass
            raise
        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            raise

    # Auth endpoints
    def register(self, email: str, username: str, password: str, password_confirm: str):
        data = {
            "email": email,
            "username": username,
            "password": password,
            "password_confirm": password_confirm,
        }
        response = self._request("POST", "/auth/register", json=data)
        if response and "access_token" in response:
            self.set_token(response["access_token"])
            self._load_profile()
        return response

    def login(self, email: str, password: str):
        data = {"email": email, "password": password}
        response = self._request("POST", "/auth/login", json=data)
        if response and "access_token" in response:
            self.set_token(response["access_token"])
            self._load_profile()
        return response

    def get_me(self):
        return self._request("GET", "/auth/me")

    def _load_profile(self):
        """Подтягивает профиль по токену и сохраняет сессию локально."""
        try:
            me = self.get_me()
        except requests.exceptions.RequestException:
            me = None
        if me:
            self.user = {
                "email": me.get("email"),
                "username": me.get("username"),
            }
        self._persist_session()

    def validate_session(self) -> bool:
        """Проверяет сохранённый токен на сервере.

        Возвращает True, если сессия действительна. При ответе 401 токен
        сбрасывается (пользователя нет или срок истёк). При сетевой ошибке
        токен сохраняется: сервер может быть просто недоступен.
        """
        if not self.token:
            return False

        try:
            me = self._request("GET", "/auth/me")
        except Exception:
            return False

        if not me:
            return False

        self.user = {
            "email": me.get("email"),
            "username": me.get("username"),
        }
        self._persist_session()
        return True

    def logout(self):
        self.clear_token()
        clear_auth()

    # Builds endpoints
    def get_builds(self, limit: int = 50, offset: int = 0):
        return self._request("GET", f"/builds?limit={limit}&offset={offset}")

    def create_build(self, name: str, description: str = None, components: list = None):
        data = {"name": name, "description": description, "components": components or []}
        return self._request("POST", "/builds", json=data)

    def update_build(self, build_id: int, name: str = None, description: str = None, components: list = None):
        data = {}
        if name is not None:
            data["name"] = name
        if description is not None:
            data["description"] = description
        if components is not None:
            data["components"] = components
        return self._request("PUT", f"/builds/{build_id}", json=data)

    def delete_build(self, build_id: int):
        return self._request("DELETE", f"/builds/{build_id}")

    # Catalog endpoints
    def get_catalog(self, category: str, search: str = None,
                    sort_by: str = None, order: str = "asc",
                    filters: dict | None = None,
                    limit: int | None = None, offset: int = 0):
        params = {"order": order}
        if search:
            params["search"] = search
        if sort_by:
            params["sort_by"] = sort_by
        if limit is not None:
            params["limit"] = limit
        if offset:
            params["offset"] = offset
        if filters:
            for field, values in filters.items():
                if values:
                    params[field] = list(values)
        return self._request("GET", f"/catalog/{category}", params=params)

    def get_catalog_filters(self, category: str):
        return self._request("GET", f"/catalog/{category}/filters")

    def get_catalog_item(self, category: str, component_id: int):
        """Полная информация о компоненте для карточки товара."""
        return self._request("GET", f"/catalog/{category}/{component_id}")

    # Compatibility endpoint
    def check_compatibility(self, components: dict[str, int]):
        data = {"components": components}
        return self._request("POST", "/compatibility/check", json=data)

    # Recommendation endpoints
    def generate_recommendations(self, budget: float, preferences: dict | None = None):
        data = {"budget": budget}
        if preferences:
            data["preferences"] = preferences
        return self._request("POST", "/recommendations/generate", json=data)

    def get_replacement_alternatives(
        self,
        components: dict[str, int],
        component_type: str,
        scenario: str | None = None,
        budget: float | None = None,
        limit: int = 20,
    ):
        data = {
            "components": components,
            "component_type": component_type,
            "limit": limit,
        }
        if scenario:
            data["scenario"] = scenario
        if budget is not None:
            data["budget"] = budget
        return self._request("POST", "/recommendations/alternatives", json=data)

    def evaluate_recommended_build(
        self,
        components: dict[str, int],
        scenario: str,
        budget: float | None = None,
    ):
        data = {"components": components, "scenario": scenario}
        if budget is not None:
            data["budget"] = budget
        return self._request("POST", "/recommendations/evaluate", json=data)

    def compare_recommended_builds(
        self,
        builds: list[dict],
        budget: float | None = None,
    ):
        data = {"builds": builds}
        if budget is not None:
            data["budget"] = budget
        return self._request("POST", "/recommendations/compare", json=data)
