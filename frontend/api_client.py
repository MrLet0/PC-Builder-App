
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_BASE_URL = "http://127.0.0.1:8000"


class APIError(Exception):
    """Ошибка запроса к PC Builder API."""


def get_catalog(category: str, limit: int = 50, offset: int = 0) -> dict:
    params = urlencode({"limit": limit, "offset": offset})
    url = f"{API_BASE_URL}/api/v1/catalog/{category}?{params}"

    request = Request(
        url,
        headers={"Accept": "application/json"},
        method="GET",
    )

    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as exc:
        raise APIError(
            f"API вернул HTTP {exc.code} для категории {category}"
        ) from exc

    except (URLError, TimeoutError, OSError) as exc:
        raise APIError(
            "Не удалось подключиться к API. Проверь, запущен ли FastAPI."
        ) from exc

    except json.JSONDecodeError as exc:
        raise APIError("API вернул некорректный JSON.") from exc
