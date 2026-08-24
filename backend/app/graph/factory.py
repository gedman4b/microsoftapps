from functools import lru_cache

from app.config import Settings, get_settings
from app.graph.base import GraphClient
from app.graph.exceptions import DelegatedAuthRequiredError
from app.graph.mock_client import MockGraphClient


@lru_cache
def _mock_client() -> GraphClient:
    return MockGraphClient()


@lru_cache
def _app_only_client() -> GraphClient:
    from app.graph.app_only_client import AppOnlyGraphClient

    settings: Settings = get_settings()
    return AppOnlyGraphClient(settings)


def get_graph_client(access_token: str | None = None) -> GraphClient:
    """Build the GraphClient for the current GRAPH_MODE.

    `access_token` is the bearer token lifted from the incoming request's
    Authorization header (only meaningful, and only required, when
    GRAPH_MODE=delegated — mock and app_only don't vary per request, so
    they're cached singletons).
    """
    settings: Settings = get_settings()

    if settings.graph_mode == "delegated":
        if not access_token:
            raise DelegatedAuthRequiredError()
        from app.graph.delegated_client import DelegatedGraphClient

        return DelegatedGraphClient(access_token)

    if settings.graph_mode == "app_only":
        return _app_only_client()

    return _mock_client()
