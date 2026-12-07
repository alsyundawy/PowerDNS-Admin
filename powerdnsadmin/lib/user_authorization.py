from flask import g, session
from flask_login import current_user

ADMINISTRATOR_ROLE = "Administrator"
OPERATOR_ROLE = "Operator"
ROLE_MANAGERS = (ADMINISTRATOR_ROLE, OPERATOR_ROLE)


def browser_session_authenticated():
    """Return whether ``current_user`` is backed by this browser session.

    Basic Authorization and REMOTE_USER request-loader identities are per-request
    credentials, not proof that sensitive self-service state belongs to the same
    browser session.
    """
    if not current_user.is_authenticated:
        return False
    if getattr(g, "_request_loader_authenticated", False):
        return False
    return str(session.get("_user_id") or "") == str(current_user.get_id())


def user_update_authorization_error(actor, target=None, requested_role_name=None, role_change=False):
    """Return an authorization error for a user update, or ``None``.

    Profile self-service remains allowed. Role changes are restricted to
    administrators and operators, may never target the actor's own role, and
    only administrators may modify administrators or grant that role.
    """
    actor_role_name = actor.role.name

    if target is not None and target.role.name == ADMINISTRATOR_ROLE and actor_role_name != ADMINISTRATOR_ROLE:
        return "You do not have permission to modify an Administrator user."

    if not role_change:
        return None

    if target is not None and target.id == actor.id:
        return "You cannot change your own role."

    if actor_role_name not in ROLE_MANAGERS:
        return "You do not have permission to change user roles."

    if requested_role_name == ADMINISTRATOR_ROLE and actor_role_name != ADMINISTRATOR_ROLE:
        return "You do not have permission to promote a user to Administrator."

    return None
