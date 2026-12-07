from flask import session

from ..models.setting import Setting
from .base import authlib_oauth_client, make_session_token_updater


def github_oauth():
    if not Setting().get("github_oauth_enabled"):
        return None

    def fetch_github_token():
        return session.get("github_token")

    authlib_params = {
        "client_id": Setting().get("github_oauth_key"),
        "client_secret": Setting().get("github_oauth_secret"),
        "request_token_params": {"scope": Setting().get("github_oauth_scope")},
        "api_base_url": Setting().get("github_oauth_api_url"),
        "request_token_url": None,
        "client_kwargs": {"scope": Setting().get("github_oauth_scope")},
        "fetch_token": fetch_github_token,
        "update_token": make_session_token_updater("github_token"),
    }

    auto_configure = Setting().get("github_oauth_auto_configure")
    server_metadata_url = Setting().get("github_oauth_metadata_url")

    if auto_configure and isinstance(server_metadata_url, str) and len(server_metadata_url.strip()) > 0:
        authlib_params["server_metadata_url"] = server_metadata_url
    else:
        authlib_params["access_token_url"] = Setting().get("github_oauth_token_url")
        authlib_params["authorize_url"] = Setting().get("github_oauth_authorize_url")

    return authlib_oauth_client.register("github", **authlib_params)
