import traceback

import bcrypt
import pyotp

try:
    import ldap
    import ldap.filter
except ImportError:
    ldap = None
from collections import OrderedDict
from io import BytesIO

import qrcode as qrc
import qrcode.image.svg as qrc_svg
from flask import current_app
from flask_login import AnonymousUserMixin
from sqlalchemy import func, orm
from sqlalchemy.exc import IntegrityError

from ..lib.totp import OTP_SECRET_MAX_LENGTH, secret_is_legacy_length, totp_matching_timecode
from .account_user import AccountUser
from .base import db
from .domain_user import DomainUser
from .role import Role
from .setting import Setting

_LDAP_REQUIRED_ERROR = "python-ldap is required for LDAP operations"


def _require_ldap(require_filter=False):
    """Fail closed when python-ldap or ldap.filter is unavailable."""
    if ldap is None or (require_filter and not hasattr(ldap, "filter")):
        raise RuntimeError(_LDAP_REQUIRED_ERROR)


class Anonymous(AnonymousUserMixin):
    def __init__(self):
        self.username = "Anonymous"


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password = db.Column(db.String(64))
    firstname = db.Column(db.String(64))
    lastname = db.Column(db.String(64))
    email = db.Column(db.String(128))
    otp_secret = db.Column(db.String(OTP_SECRET_MAX_LENGTH))
    otp_pending_secret = db.Column(db.String(OTP_SECRET_MAX_LENGTH))
    otp_last_used = db.Column(db.BigInteger)
    confirmed = db.Column(db.SmallInteger, nullable=False, default=0)
    role_id = db.Column(db.Integer, db.ForeignKey("role.id"))
    role = db.relationship("Role", back_populates="users", lazy=True)
    accounts = None

    def __init__(
        self,
        id=None,
        username=None,
        password=None,
        plain_text_password=None,
        firstname=None,
        lastname=None,
        role_id=None,
        email=None,
        otp_secret=None,
        otp_pending_secret=None,
        otp_last_used=None,
        confirmed=False,
        reload_info=True,
    ):
        self.id = id
        self.username = username
        self.password = password
        self.plain_text_password = plain_text_password
        self.firstname = firstname
        self.lastname = lastname
        self.role_id = role_id
        self.email = email
        self.otp_secret = otp_secret
        self.otp_pending_secret = otp_pending_secret
        self.otp_last_used = otp_last_used
        self.confirmed = confirmed

        if reload_info:
            user_info = self.get_user_info_by_id() if id else self.get_user_info_by_username()

            if user_info:
                self.id = user_info.id
                self.username = user_info.username
                self.firstname = user_info.firstname
                self.lastname = user_info.lastname
                self.email = user_info.email
                self.role_id = user_info.role_id
                self.otp_secret = user_info.otp_secret
                self.otp_pending_secret = user_info.otp_pending_secret
                self.otp_last_used = user_info.otp_last_used
                self.confirmed = user_info.confirmed

    def is_authenticated(self):
        return True

    def is_active(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    def __repr__(self):
        return "<User {0}>".format(self.username)

    def _totp_uri(self, secret):
        return "otpauth://totp/{0}:{1}?secret={2}&issuer=PowerDNS-Admin".format(
            Setting().get("site_name"), self.username, secret
        )

    def get_totp_uri(self):
        return self._totp_uri(self.otp_secret)

    def get_pending_totp_uri(self):
        return self._totp_uri(self.otp_pending_secret)

    def verify_totp(self, token):
        """Validate a TOTP token and consume its time step.

        Only the current step and its immediate neighbours are accepted, and a
        step is atomically marked as used so the same token cannot be replayed
        by an attacker who observed it (for example over a shoulder or in a
        proxy log) while it is still inside the validity window.
        """
        matched_timecode = totp_matching_timecode(self.otp_secret, token)
        if self.id is None or matched_timecode is None:
            return False

        try:
            # A conditional UPDATE lets the database arbitrate concurrent
            # attempts: exactly one request can claim a given time step.
            claimed = User.query.filter(
                User.id == self.id,
                db.or_(User.otp_last_used.is_(None), User.otp_last_used < matched_timecode),
            ).update(
                {User.otp_last_used: matched_timecode},
                synchronize_session=False,
            )
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Cannot record OTP usage for user {0}".format(self.username))
            return False

        if claimed == 1:
            self.otp_last_used = matched_timecode
        return claimed == 1

    def otp_secret_pending_confirmation(self):
        """Return whether an unconfirmed secret is waiting to be activated."""
        return bool(self.otp_pending_secret) and not bool(self.otp_secret)

    @property
    def otp_secret_is_legacy(self):
        """Return whether the enrolled active secret is below the strict bit floor."""
        return secret_is_legacy_length(self.otp_secret)

    def begin_otp_enrollment(self):
        """Create or return an inactive 160-bit pending secret awaiting verification."""
        for _attempt in range(2):
            user = User.query.filter(User.username == self.username).first()
            if user is None:
                return None
            db.session.refresh(user)
            if user.otp_secret:
                return None
            if user.otp_pending_secret:
                self.otp_pending_secret = user.otp_pending_secret
                return user.otp_pending_secret

            secret = pyotp.random_base32()
            claimed = User.query.filter(
                User.id == user.id,
                db.or_(User.otp_pending_secret.is_(None), User.otp_pending_secret == ""),
                db.or_(User.otp_secret.is_(None), User.otp_secret == ""),
            ).update(
                {User.otp_pending_secret: secret},
                synchronize_session=False,
            )
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                current_app.logger.exception("Cannot start OTP enrollment for user {0}".format(self.username))
                return None
            if claimed == 1:
                self.otp_pending_secret = secret
                return secret
        return None

    def confirm_otp_enrollment(self, token):
        """Promote ``otp_pending_secret`` to ``otp_secret`` once a code matches."""
        user = User.query.filter(User.username == self.username).first()
        if user is None:
            return False
        db.session.refresh(user)
        if user.otp_secret or not user.otp_pending_secret:
            return False

        pending_secret = user.otp_pending_secret
        matched_timecode = totp_matching_timecode(pending_secret, token)
        if matched_timecode is None:
            return False

        claimed = User.query.filter(
            User.id == user.id,
            User.otp_pending_secret == pending_secret,
            db.or_(User.otp_secret.is_(None), User.otp_secret == ""),
        ).update(
            {
                User.otp_secret: pending_secret,
                User.otp_pending_secret: None,
                User.otp_last_used: matched_timecode,
            },
            synchronize_session=False,
        )
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Cannot confirm OTP enrollment for user {0}".format(self.username))
            return False
        if claimed != 1:
            return False

        self.otp_secret = pending_secret
        self.otp_pending_secret = None
        self.otp_last_used = matched_timecode
        return True

    def cancel_otp_enrollment(self):
        """Discard a pending TOTP secret without modifying active MFA."""
        user = User.query.filter(User.username == self.username).first()
        if user is None:
            return False
        user.otp_pending_secret = None
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return False
        self.otp_pending_secret = None
        return True

    def disable_otp(self):
        """Disable active MFA and clear any pending secret or replay state."""
        user = User.query.filter(User.username == self.username).first()
        if user is None:
            return False
        user.otp_secret = ""
        user.otp_pending_secret = None
        user.otp_last_used = None
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return False
        self.otp_secret = ""
        self.otp_pending_secret = None
        self.otp_last_used = None
        return True

    def get_hashed_password(self, plain_text_password=None):
        # Hash a password for the first time
        #   (Using bcrypt, the salt is saved into the hash itself)
        if plain_text_password is None:
            return plain_text_password

        pw = plain_text_password if plain_text_password else self.plain_text_password
        return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt())

    def check_password(self, hashed_password):
        # Check hashed password. Using bcrypt, the salt is saved into the hash itself
        if hasattr(self, "plain_text_password"):
            if self.plain_text_password is not None:
                return bcrypt.checkpw(self.plain_text_password.encode("utf-8"), hashed_password.encode("utf-8"))
        return False

    def get_user_info_by_id(self):
        if self.id is None:
            return None
        return db.session.get(User, int(self.id))

    def get_user_info_by_username(self):
        user_info = User.query.filter(User.username == self.username).first()
        return user_info

    def ldap_init_conn(self):
        _require_ldap()
        ldap.set_option(ldap.OPT_X_TLS_REQUIRE_CERT, ldap.OPT_X_TLS_NEVER)
        conn = ldap.initialize(Setting().get("ldap_uri"))
        conn.set_option(ldap.OPT_REFERRALS, ldap.OPT_OFF)
        conn.set_option(ldap.OPT_PROTOCOL_VERSION, 3)
        conn.set_option(ldap.OPT_X_TLS_DEMAND, True)
        conn.set_option(ldap.OPT_DEBUG_LEVEL, 255)
        conn.protocol_version = ldap.VERSION3
        return conn

    def escape_filter_chars(self, filter_str):
        """
        Escape chars for ldap search
        """
        _require_ldap(require_filter=True)
        return ldap.filter.escape_filter_chars(str(filter_str or ""))

    def ldap_search(
        self,
        search_filter=None,
        base_dn=None,
        retrieve_attributes=None,
        searchFilter=None,
        baseDN=None,
        retrieveAttributes=None,
    ):
        _require_ldap()
        search_filter = search_filter or searchFilter
        base_dn = base_dn or baseDN
        retrieve_attributes = retrieve_attributes or retrieveAttributes
        search_scope = ldap.SCOPE_SUBTREE

        try:
            conn = self.ldap_init_conn()
            if Setting().get("ldap_type") == "ad":
                conn.simple_bind_s("{0}@{1}".format(self.username, Setting().get("ldap_domain")), self.password)
            else:
                conn.simple_bind_s(Setting().get("ldap_admin_username"), Setting().get("ldap_admin_password"))
            ldap_result_id = conn.search(base_dn, search_scope, search_filter, retrieve_attributes)
            result_set = []

            while 1:
                result_type, result_data = conn.result(ldap_result_id, 0)
                if result_data == []:
                    break
                else:
                    if result_type == ldap.RES_SEARCH_ENTRY:
                        result_set.append(result_data)
            return result_set

        except ldap.LDAPError:
            current_app.logger.exception("LDAP search failed for base_dn: {0}".format(base_dn))

    def ldap_auth(self, ldap_username, password):
        _require_ldap()
        try:
            conn = self.ldap_init_conn()
            conn.simple_bind_s(ldap_username, password)
            return True
        except ldap.LDAPError:
            current_app.logger.exception("LDAP authentication failed")
            return False

    def is_validate(self, method, src_ip="", trust_user=False):
        """
        Validate user credential
        """
        role_name = "User"

        if method == "LOCAL":
            user_info = User.query.filter(User.username == self.username).first()

            if user_info:
                if trust_user or (user_info.password and self.check_password(user_info.password)):
                    current_app.logger.info(
                        'User "{0}" logged in successfully. Authentication request from {1}'.format(
                            self.username, src_ip
                        )
                    )
                    return True
                current_app.logger.error(
                    'User "{0}" inputted a wrong password. Authentication request from {1}'.format(
                        self.username, src_ip
                    )
                )
                return False

            current_app.logger.warning(
                'User "{0}" does not exist. Authentication request from {1}'.format(self.username, src_ip)
            )
            return False

        if method == "LDAP":
            _require_ldap(require_filter=True)
            LDAP_TYPE = Setting().get("ldap_type")
            LDAP_BASE_DN = Setting().get("ldap_base_dn")
            LDAP_FILTER_BASIC = Setting().get("ldap_filter_basic")
            LDAP_FILTER_USERNAME = Setting().get("ldap_filter_username")
            LDAP_FILTER_GROUP = Setting().get("ldap_filter_group")
            LDAP_FILTER_GROUPNAME = Setting().get("ldap_filter_groupname")
            LDAP_ADMIN_GROUP = Setting().get("ldap_admin_group")
            LDAP_OPERATOR_GROUP = Setting().get("ldap_operator_group")
            LDAP_USER_GROUP = Setting().get("ldap_user_group")
            LDAP_GROUP_SECURITY_ENABLED = Setting().get("ldap_sg_enabled")

            # validate AD user password
            if Setting().get("ldap_type") == "ad" and not trust_user:
                ldap_username = "{0}@{1}".format(self.username, Setting().get("ldap_domain"))
                if not self.ldap_auth(ldap_username, self.password):
                    current_app.logger.error(
                        'User "{0}" input a wrong LDAP password. Authentication request from {1}'.format(
                            self.username, src_ip
                        )
                    )
                    return False

            # Escape user-controlled username before using it in LDAP filter
            escaped_username = ldap.filter.escape_filter_chars(str(self.username or ""))
            search_filter = "(&({0}={1}){2})".format(LDAP_FILTER_USERNAME, escaped_username, LDAP_FILTER_BASIC)
            current_app.logger.debug("Ldap searchFilter {0}".format(search_filter))

            ldap_result = self.ldap_search(search_filter, LDAP_BASE_DN)
            current_app.logger.debug("Ldap search result: {0}".format(ldap_result))

            if not ldap_result:
                current_app.logger.warning(
                    'LDAP User "{0}" does not exist. Authentication request from {1}'.format(self.username, src_ip)
                )
                return False
            else:
                try:
                    ldap_username = ldap.filter.escape_filter_chars(ldap_result[0][0][0])

                    if Setting().get("ldap_type") != "ad" and not trust_user:
                        # validate ldap user password
                        if not self.ldap_auth(ldap_username, self.password):
                            current_app.logger.error(
                                'User "{0}" input a wrong LDAP password. Authentication request from {1}'.format(
                                    self.username, src_ip
                                )
                            )
                            return False

                    # check if LDAP_GROUP_SECURITY_ENABLED is True
                    # user can be assigned to ADMIN or USER role.
                    if LDAP_GROUP_SECURITY_ENABLED:
                        try:
                            if LDAP_TYPE == "ldap":
                                group_search_filter = "(&({0}={1}){2})".format(
                                    LDAP_FILTER_GROUPNAME, ldap_username, LDAP_FILTER_GROUP
                                )
                                current_app.logger.debug("Ldap groupSearchFilter {0}".format(group_search_filter))
                                if LDAP_ADMIN_GROUP and self.ldap_search(group_search_filter, LDAP_ADMIN_GROUP):
                                    role_name = "Administrator"
                                    current_app.logger.info(
                                        'User {0} is part of the "{1}" group that allows admin access to PowerDNS-Admin'.format(
                                            self.username, LDAP_ADMIN_GROUP
                                        )
                                    )
                                elif LDAP_OPERATOR_GROUP and self.ldap_search(group_search_filter, LDAP_OPERATOR_GROUP):
                                    role_name = "Operator"
                                    current_app.logger.info(
                                        'User {0} is part of the "{1}" group that allows operator access to PowerDNS-Admin'.format(
                                            self.username, LDAP_OPERATOR_GROUP
                                        )
                                    )
                                elif LDAP_USER_GROUP and self.ldap_search(group_search_filter, LDAP_USER_GROUP):
                                    current_app.logger.info(
                                        'User {0} is part of the "{1}" group that allows user access to PowerDNS-Admin'.format(
                                            self.username, LDAP_USER_GROUP
                                        )
                                    )
                                else:
                                    current_app.logger.error(
                                        "User {0} is not part of any security groups that allow access to PowerDNS-Admin".format(
                                            self.username
                                        )
                                    )
                                    return False
                            elif LDAP_TYPE == "ad":
                                ldap_group_security_roles = OrderedDict(
                                    Administrator=LDAP_ADMIN_GROUP,
                                    Operator=LDAP_OPERATOR_GROUP,
                                    User=LDAP_USER_GROUP,
                                )
                                user_dn = ldap.filter.escape_filter_chars(str(ldap_result[0][0][0] or ""))
                                sf_groups = ""

                                for group in ldap_group_security_roles.values():
                                    if not group:
                                        continue

                                    sf_groups += f"(distinguishedName={group})"

                                sf_member_user = f"(member:1.2.840.113556.1.4.1941:={user_dn})"
                                search_filter = f"(&(|{sf_groups}){sf_member_user})"
                                current_app.logger.debug(f"LDAP groupSearchFilter '{search_filter}'")

                                ldap_user_groups = [
                                    group[0][0] for group in self.ldap_search(search_filter, LDAP_BASE_DN)
                                ]

                                if not ldap_user_groups:
                                    current_app.logger.error(
                                        f"User '{self.username}' "
                                        "does not belong to any group "
                                        "while LDAP_GROUP_SECURITY_ENABLED is ON"
                                    )
                                    return False

                                current_app.logger.debug(
                                    f"LDAP User security groups for user '{self.username}':  ".join(ldap_user_groups)
                                )

                                for role, ldap_group in ldap_group_security_roles.items():
                                    # Continue when groups is not defined or
                                    # user is'nt member of LDAP group
                                    if not ldap_group or ldap_group not in ldap_user_groups:
                                        continue

                                    role_name = role
                                    current_app.logger.info(
                                        f"User '{self.username}' member of "
                                        f"the '{ldap_group}' group that allows "
                                        f"'{role}' access to to PowerDNS-Admin"
                                    )

                                    # Stop loop on first found
                                    break

                            else:
                                current_app.logger.error("Invalid LDAP type")
                                return False
                        except Exception:
                            current_app.logger.error(
                                'LDAP group lookup for user "{0}" has failed. Authentication request from {1}'.format(
                                    self.username, src_ip
                                )
                            )
                            current_app.logger.debug(traceback.format_exc())
                            return False

                except Exception:
                    current_app.logger.exception("Wrong LDAP configuration")
                    return False

            # create user if not exist in the db
            if not User.query.filter(User.username == self.username).first():
                self.firstname = self.username
                self.lastname = ""
                try:
                    # try to get user's firstname, lastname and email address from LDAP attributes
                    if LDAP_TYPE == "ldap":
                        self.firstname = ldap_result[0][0][1]["givenName"][0].decode("utf-8")
                        self.lastname = ldap_result[0][0][1]["sn"][0].decode("utf-8")
                        self.email = ldap_result[0][0][1]["mail"][0].decode("utf-8")
                    elif LDAP_TYPE == "ad":
                        self.firstname = ldap_result[0][0][1]["name"][0].decode("utf-8")
                        self.email = ldap_result[0][0][1]["userPrincipalName"][0].decode("utf-8")
                except Exception as e:
                    current_app.logger.warning("Reading ldap data threw an exception {0}".format(e))
                    current_app.logger.debug(traceback.format_exc())

                # first register user will be in Administrator role
                if User.query.count() == 0:
                    self.role_id = Role.get_id_by_name("Administrator")
                else:
                    self.role_id = Role.get_id_by_name(role_name or "User")

                self.create_user()
                current_app.logger.info('Created user "{0}" in the DB'.format(self.username))

            # user already exists in database, set their role based on group membership (if enabled)
            if LDAP_GROUP_SECURITY_ENABLED:
                self.set_role(role_name)

            return True
        else:
            current_app.logger.error("Unsupported authentication method")
            return False

    def create_user(self):
        """
        If user logged in successfully via LDAP in the first time
        We will create a local user (in DB) in order to manage user
        profile such as name, roles,...
        """

        # Set an invalid password hash for non local users
        self.password = "*"

        db.session.add(self)
        db.session.commit()

    def create_local_user(self):
        """
        Create local user witch stores username / password in the DB
        """
        # check if username existed
        user = User.query.filter(func.lower(User.username) == self.username.lower()).first()
        if user:
            return {"status": False, "msg": "Username is already in use"}

        # check if email existed
        if self.email:
            user = User.query.filter(func.lower(User.email) == self.email.lower()).first()
            if user:
                return {"status": False, "msg": "Email address is already in use"}

        # first register user will be in Administrator role
        if self.role_id is None:
            self.role_id = Role.get_id_by_name("User")
        if User.query.count() == 0:
            self.role_id = Role.get_id_by_name("Administrator")

        if getattr(self, "plain_text_password", None):
            self.password = self.get_hashed_password(self.plain_text_password)
        elif not self.password:
            self.password = "*"

        if self.password and self.password != "*":
            self.password = self.password.decode("utf-8")

        try:
            db.session.add(self)
            db.session.commit()
        except IntegrityError:
            # A concurrent request can pass the checks above before this one
            # commits, or a case-insensitive duplicate slipped through.
            db.session.rollback()
            return {"status": False, "msg": "Username or email address is already in use"}
        except Exception:
            db.session.rollback()
            return {"status": False, "msg": "Could not create user"}

        return {"status": True, "msg": "Created user successfully"}

    def update_local_user(self):
        """
        Update local user
        """
        # Sanity check - account name
        if self.username == "":
            return {"status": False, "msg": "No user name specified"}

        # read user and check that it exists
        user = User.query.filter(User.username == self.username).first()
        if not user:
            return {"status": False, "msg": "User does not exist"}

        # check if new email exists (only if changed)
        if user.email != self.email:
            checkuser = User.query.filter(User.email == self.email).first()
            if checkuser:
                return {"status": False, "msg": "New email address is already in use"}

        user.firstname = self.firstname
        user.lastname = self.lastname
        user.email = self.email

        # store new password hash (only if non-empty password supplied)
        if getattr(self, "plain_text_password", None):
            user.password = self.get_hashed_password(self.plain_text_password).decode("utf-8")

        db.session.commit()
        return {"status": True, "msg": "User updated successfully"}

    def update_profile(self, enable_otp=None):
        """
        Update user profile
        """
        user = User.query.filter(User.username == self.username).first()
        if not user:
            return False

        user.firstname = self.firstname if self.firstname else user.firstname
        user.lastname = self.lastname if self.lastname else user.lastname

        if getattr(self, "plain_text_password", None):
            user.password = self.get_hashed_password(self.plain_text_password).decode("utf-8")

        if self.email:
            # Can not update to a new email that
            # already been used.
            existing_email = User.query.filter(User.email == self.email, User.username != self.username).first()
            if existing_email:
                return False
            # If need to verify new email,
            # update the "confirmed" status.
            if user.email != self.email:
                user.email = self.email
                if Setting().get("verify_user_email"):
                    user.confirmed = 0

        if enable_otp is not None:
            if enable_otp:
                if not user.otp_secret and not user.otp_pending_secret:
                    user.otp_pending_secret = pyotp.random_base32()
            else:
                user.otp_secret = ""
                user.otp_pending_secret = None
                user.otp_last_used = None

        try:
            db.session.add(user)
            db.session.commit()
            return True
        except Exception:
            db.session.rollback()
            return False

    def update_confirmed(self, confirmed):
        """
        Update user email confirmation status
        """
        self.confirmed = confirmed
        db.session.commit()

    def get_domains(self):
        """
        Get list of zones which the user is granted to have
        access.

        Note: This doesn't include the permission granting from Account
        which user belong to
        """
        return self.get_domain_query().all()

    def get_user_domains(self):
        from .account import Account
        from .domain import Domain

        domains = (
            db.session.query(Domain)
            .outerjoin(DomainUser, Domain.id == DomainUser.domain_id)
            .outerjoin(Account, Domain.account_id == Account.id)
            .outerjoin(AccountUser, Account.id == AccountUser.account_id)
            .filter(db.or_(DomainUser.user_id == self.id, AccountUser.user_id == self.id))
            .all()
        )
        return domains

    def delete(self):
        """
        Delete a user
        """
        # revoke all user privileges first
        self.revoke_privilege()

        try:
            User.query.filter(User.username == self.username).delete()
            db.session.commit()
            return True
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Cannot delete user {0} from DB".format(self.username))
            return False

    def revoke_privilege(self, update_user=False):
        """
        Revoke all privileges from a user
        """
        user = User.query.filter(User.username == self.username).first()

        if user:
            user_id = user.id
            try:
                DomainUser.query.filter(DomainUser.user_id == user_id).delete()
                if update_user:
                    AccountUser.query.filter(AccountUser.user_id == user_id).delete()
                db.session.commit()
                return True
            except Exception:
                db.session.rollback()
                current_app.logger.exception("Cannot revoke user {0} privileges".format(self.username))
                return False
        return False

    def set_role(self, role_name):
        role = Role.query.filter(Role.name == role_name).first()
        if role:
            user = User.query.filter(User.username == self.username).first()
            user.role_id = role.id
            db.session.commit()
            return {"status": True, "msg": "Set user role successfully"}
        else:
            return {"status": False, "msg": "Role does not exist"}

    @orm.reconstructor
    def set_account(self):
        self.accounts = self.get_accounts()

    def get_accounts(self):
        """
        Get accounts associated with this user
        """
        from .account import Account

        accounts = []
        query = (
            db.session.query(AccountUser, Account)
            .filter(self.id == AccountUser.user_id)
            .filter(Account.id == AccountUser.account_id)
            .order_by(Account.name)
            .all()
        )
        for q in query:
            accounts.append(q[1])
        return accounts

    def _qrcode_value(self, totp_uri):
        img = qrc.make(totp_uri, image_factory=qrc_svg.SvgPathImage)
        stream = BytesIO()
        img.save(stream)
        return stream.getvalue()

    def get_qrcode_value(self):
        return self._qrcode_value(self.get_totp_uri())

    def get_pending_qrcode_value(self):
        return self._qrcode_value(self.get_pending_totp_uri())

    def read_entitlements(self, key):
        """
        Get entitlements from ldap server associated with this user
        """
        _require_ldap(require_filter=True)
        LDAP_BASE_DN = Setting().get("ldap_base_dn")
        LDAP_FILTER_USERNAME = Setting().get("ldap_filter_username")
        LDAP_FILTER_BASIC = Setting().get("ldap_filter_basic")
        escaped_username = ldap.filter.escape_filter_chars(str(self.username or ""))
        search_filter = "(&({0}={1}){2})".format(LDAP_FILTER_USERNAME, escaped_username, LDAP_FILTER_BASIC)
        current_app.logger.debug("Ldap searchFilter {0}".format(search_filter))
        ldap_result = self.ldap_search(search_filter, LDAP_BASE_DN, [key])
        current_app.logger.debug("Ldap search result: {0}".format(ldap_result))
        entitlements = []
        if ldap_result:
            res_dict = ldap_result[0][0][1]
            if len(res_dict) != 0:
                for entitlement in res_dict[key]:
                    entitlements.append(entitlement.decode("utf-8"))
            else:
                e = "Not found value in the autoprovisioning attribute field "
                current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
        return entitlements

    def update_user(self, entitlements):
        """
        Update user associations based on ldap attribute
        """
        correct_entitlements = get_correct_entitlements(entitlements)
        if len(correct_entitlements) != 0:
            self.revoke_privilege(True)
            for entitlement in correct_entitlements:
                arguments = entitlement.split(":")
                ent_args = arguments[arguments.index("powerdns-admin") + 1 :]
                role = ent_args[0]
                self.set_role(role)
                if (role == "User") and len(ent_args) > 1:
                    current_domains = get_user_info(self.get_user_domains())
                    current_accounts = get_user_info(self.get_accounts())
                    domain = ent_args[1]
                    self.add_missing_domain(domain, current_domains)
                    if len(ent_args) > 2:
                        account = ent_args[2]
                        self.add_missing_account(account, current_accounts)

    updateUser = update_user

    def add_missing_domain(self, autoprovision_domain, current_domains):
        """
        Add domain gathered by autoprovisioning to the current zones list of a user
        """
        from ..models.domain import Domain

        user = db.session.query(User).filter(User.username == self.username).first()
        if autoprovision_domain not in current_domains:
            domain = db.session.query(Domain).filter(Domain.name == autoprovision_domain).first()
            if domain is not None:
                domain.add_user(user)

    addMissingDomain = add_missing_domain

    def add_missing_account(self, autoprovision_account, current_accounts):
        """
        Add account gathered by autoprovisioning to the current accounts list of a user
        """
        from ..models.account import Account

        user = db.session.query(User).filter(User.username == self.username).first()
        if autoprovision_account not in current_accounts:
            account = db.session.query(Account).filter(Account.name == autoprovision_account).first()
            if account is not None:
                account.add_user(user)

    addMissingAccount = add_missing_account


def get_correct_entitlements(entitlements):
    """
    Gather a list of valid records from the ldap attribute given
    """
    urn_value = Setting().get("urn_value")
    urn_args = [x.lower() for x in urn_value.split(":")]
    result_entitlements = []
    for entitlement in entitlements:
        arguments = entitlement.split(":")

        if "powerdns-admin" in arguments:
            prefix = arguments[0 : arguments.index("powerdns-admin")]
            prefix = [x.lower() for x in prefix]
            if prefix != urn_args:
                e = "Typo in first part of urn value"
                current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
                continue

        else:
            e = "Entry not a PowerDNS-Admin record"
            current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
            continue

        if len(arguments) <= len(urn_args) + 1:  # prefix:powerdns-admin
            e = "No value given after the prefix"
            current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
            continue

        ent_args = arguments[arguments.index("powerdns-admin") + 1 :]
        role = ent_args[0]
        roles = Role.query.all()
        role_names = get_role_names(roles)

        if role not in role_names:
            e = "Role given by entry not a role availabe in PowerDNS-Admin. Check for spelling errors"
            current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
            continue

        if len(ent_args) > 1:
            if role != "User":
                e = "Too many arguments for Admin or Operator"
                current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
                continue
            else:
                if len(ent_args) <= 3:
                    if ent_args[1] and not check_if_domain_exists(ent_args[1]):
                        continue
                    if len(ent_args) == 3:
                        if ent_args[2] and not check_if_account_exists(ent_args[2]):
                            continue
                else:
                    e = "Too many arguments"
                    current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
                    continue

        result_entitlements.append(entitlement)

    return result_entitlements


getCorrectEntitlements = get_correct_entitlements


def check_if_domain_exists(domain_name):
    from ..models.domain import Domain

    domain = db.session.query(Domain).filter(Domain.name == domain_name)
    if len(domain.all()) == 0:
        e = domain_name + " is not found in the database"
        current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
        return False
    return True


checkIfDomainExists = check_if_domain_exists


def check_if_account_exists(account_name):
    from ..models.account import Account

    account = db.session.query(Account).filter(Account.name == account_name)
    if len(account.all()) == 0:
        e = account_name + " is not found in the database"
        current_app.logger.warning("Cannot apply autoprovisioning on user: {}".format(e))
        return False
    return True


checkIfAccountExists = check_if_account_exists


def get_role_names(roles):
    """
    returns all the roles available in database in string format
    """
    roles_list = []
    for role in roles:
        roles_list.append(role.name)
    return roles_list


def get_user_info(domains_or_accounts):
    current = []
    for domain_or_account in domains_or_accounts:
        current.append(domain_or_account.name)
    return current


getUserInfo = get_user_info
