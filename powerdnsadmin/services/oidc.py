from collections.abc import Mapping

from ..models.setting import Setting
from .base import authlib_oauth_client, make_session_token_updater


def _ensure_openid_scope(scope):
    """Ensure the required ``openid`` scope is present once in configured OIDC scopes."""
    parts = str(scope or "").split()
    if "openid" not in parts:
        parts.insert(0, "openid")
    return " ".join(parts)


def merge_oidc_claims(token, userinfo):
    """Combine ID-token claims embedded in *token* with fetched *userinfo* claims."""
    merged = {}
    if isinstance(token, Mapping):
        id_claims = token.get("userinfo")
        if isinstance(id_claims, Mapping):
            merged.update(id_claims)
    if isinstance(userinfo, Mapping):
        merged.update(userinfo)
    return merged


def oidc_oauth():
    if not Setting().get("oidc_oauth_enabled"):
        return None

    from flask import session

    def fetch_oidc_token():
        return session.get("oidc_token")

    authlib_params = {
        "client_id": Setting().get("oidc_oauth_key"),
        "client_secret": Setting().get("oidc_oauth_secret"),
        "api_base_url": Setting().get("oidc_oauth_api_url"),
        "request_token_url": None,
        "client_kwargs": {"scope": _ensure_openid_scope(Setting().get("oidc_oauth_scope"))},
        "fetch_token": fetch_oidc_token,
        "update_token": make_session_token_updater("oidc_token"),
    }

    auto_configure = Setting().get("oidc_oauth_auto_configure")
    server_metadata_url = Setting().get("oidc_oauth_metadata_url")

    if auto_configure and isinstance(server_metadata_url, str) and len(server_metadata_url.strip()) > 0:
        authlib_params["server_metadata_url"] = server_metadata_url
    else:
        authlib_params["access_token_url"] = Setting().get("oidc_oauth_token_url")
        authlib_params["authorize_url"] = Setting().get("oidc_oauth_authorize_url")

    return authlib_oauth_client.register("oidc", **authlib_params)
