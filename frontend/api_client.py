import json
import requests
from typing import Any


class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000/api/v1"):
        self.base_url = base_url
        self.token: str | None = None

    def set_token(self, token: str):
        self.token = token

    def clear_token(self):
        self.token = None

    def _get_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(self, method: str, endpoint: str, **kwargs) -> dict[str, Any] | list | None:
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        try:
            response = requests.request(method, url, headers=headers, **kwargs)
            if response.status_code == 204:
                return None
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    print(f"Error detail: {error_detail}")
                except:
                    pass
            raise

    # Auth endpoints
    def register(self, email: str, username: str, password: str, password_confirm: str, full_name: str = None):
        data = {
            "email": email,
            "username": username,
            "password": password,
            "password_confirm": password_confirm,
        }
        if full_name:
            data["full_name"] = full_name
        response = self._request("POST", "/auth/register", json=data)
        if response and "access_token" in response:
            self.set_token(response["access_token"])
        return response

    def login(self, email: str, password: str):
        data = {"email": email, "password": password}
        response = self._request("POST", "/auth/login", json=data)
        if response and "access_token" in response:
            self.set_token(response["access_token"])
        return response

    def logout(self):
        self.clear_token()

    # Builds endpoints
    def get_builds(self, limit: int = 50, offset: int = 0):
        return self._request("GET", f"/builds?limit={limit}&offset={offset}")

    def create_build(self, name: str, description: str = None, components: list = None):
        data = {"name": name, "description": description, "components": components or []}
        return self._request("POST", "/builds", json=data)

    def get_build(self, build_id: int):
        return self._request("GET", f"/builds/{build_id}")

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
    def get_catalog(self, category: str, limit: int = 50, offset: int = 0, search: str = None, sort_by: str = None, order: str = "asc"):
        params = f"?limit={limit}&offset={offset}&order={order}"
        if search:
            params += f"&search={search}"
        if sort_by:
            params += f"&sort_by={sort_by}"
        return self._request("GET", f"/catalog/{category}{params}")

    # Compatibility endpoint
    def check_compatibility(self, components: dict[str, int]):
        data = {"components": components}
        return self._request("POST", "/compatibility/check", json=data)
