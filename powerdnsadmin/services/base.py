from collections.abc import Mapping

from authlib.integrations.flask_client import OAuth
from flask import session

authlib_oauth_client = OAuth()


def make_session_token_updater(session_key):
    """Return an Authlib ``update_token`` callback for *session_key*.

    Authlib may pass extra keyword arguments (for example ``refresh_token`` or
    ``access_token``) when refreshing tokens, so the callback accepts ``**kwargs``
    and merges partial provider responses cleanly over any existing token mapping.
    """

    def update_token(token, **kwargs):
        merged = {}
        existing = session.get(session_key)
        if isinstance(existing, Mapping):
            merged.update(existing)
        if isinstance(token, Mapping):
            merged.update(token)
        for field in ("refresh_token", "access_token"):
            if field in kwargs and field not in merged:
                merged[field] = kwargs[field]
        session[session_key] = merged
        return merged

    return update_token
