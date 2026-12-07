from flask import session

from ..models.setting import Setting
from .base import authlib_oauth_client, make_session_token_updater


def google_oauth():
    if not Setting().get("google_oauth_enabled"):
        return None

    def fetch_google_token():
        return session.get("google_token")

    authlib_params = {
        "client_id": Setting().get("google_oauth_client_id"),
        "client_secret": Setting().get("google_oauth_client_secret"),
        "api_base_url": Setting().get("google_base_url"),
        "request_token_url": None,
        "client_kwargs": {"scope": Setting().get("google_oauth_scope")},
        "fetch_token": fetch_google_token,
        "update_token": make_session_token_updater("google_token"),
    }

    auto_configure = Setting().get("google_oauth_auto_configure")
    server_metadata_url = Setting().get("google_oauth_metadata_url")

    if auto_configure and isinstance(server_metadata_url, str) and len(server_metadata_url.strip()) > 0:
        authlib_params["server_metadata_url"] = server_metadata_url
    else:
        authlib_params["access_token_url"] = Setting().get("google_token_url")
        authlib_params["authorize_url"] = Setting().get("google_authorize_url")

    return authlib_oauth_client.register("google", **authlib_params)
