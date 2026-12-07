# Supported environment variables

| Variable                       | Description                                                               | Required | Default value             |
| ------------------------------ | ------------------------------------------------------------------------- | -------- | ------------------------- |
| BIND_ADDRESS                   | Bind IP/host address for Gunicorn                                         | N        | `0.0.0.0`                 |
| CSRF_COOKIE_SECURE             | Require HTTPS for CSRF cookies                                            | N        | `True` (env-configurable) |
| SESSION_TYPE                   | Session backend (`filesystem` or `sqlalchemy`)                            | N        | `sqlalchemy`              |
| LDAP_ENABLED                   | Enable LDAP authentication                                                | N        | `False`                   |
| LOCAL_DB_ENABLED               | Enable local database authentication                                      | N        | `True`                    |
| LOG_LEVEL                      | Gunicorn/App logging level                                                | N        | `WARNING`                 |
| PDNS_ADMIN_LOG_LEVEL           | Application root logger level (`WARNING`, `INFO`, `DEBUG`)                | N        | `WARNING`                 |
| MAIL_DEBUG                     | Enable SMTP debug output                                                  | N        | `False`                   |
| MAIL_DEFAULT_SENDER            | Default email sender address                                              | N        | `""`                      |
| MAIL_PASSWORD                  | SMTP authentication password                                              | N        | `""`                      |
| MAIL_PORT                      | SMTP server port                                                          | N        | `25`                      |
| MAIL_SERVER                    | SMTP server hostname                                                      | N        | `""`                      |
| MAIL_USERNAME                  | SMTP authentication username                                              | N        | `""`                      |
| MAIL_USE_SSL                   | Enable SSL for SMTP                                                       | N        | `False`                   |
| MAIL_USE_TLS                   | Enable TLS for SMTP                                                       | N        | `False`                   |
| OFFLINE_MODE                   | Disable external asset/CDN lookups                                        | N        | `False`                   |
| OIDC_OAUTH_API_URL             | OpenID Connect API base URL                                               | N        | `""`                      |
| OIDC_OAUTH_AUTHORIZE_URL       | OpenID Connect authorize endpoint URL                                     | N        | `""`                      |
| OIDC_OAUTH_TOKEN_URL           | OpenID Connect token endpoint URL                                         | N        | `""`                      |
| OIDC_OAUTH_METADATA_URL        | OpenID Connect well-known metadata URL                                    | N        | `""`                      |
| PORT                           | Listening HTTP port                                                       | N        | `9191`                    |
| SERVER_EXTERNAL_SSL            | Forceful override of URL schema detection when using the `url_for` method | N        | `None`                    |
| REMOTE_USER_COOKIES            | Cookies stripped on remote-user logout                                    | N        | `""`                      |
| REMOTE_USER_LOGOUT_URL         | Redirect URL on remote-user logout                                        | N        | `""`                      |
| SALT                           | Custom password hashing salt                                              | N        | _(auto)_                  |
| SAML_ASSERTION_ENCRYPTED       | Expect encrypted SAML assertions                                          | N        | `False`                   |
| SAML_ATTRIBUTE_ACCOUNT         | SAML attribute mapped to accounts                                         | N        | `""`                      |
| SAML_ATTRIBUTE_ADMIN           | SAML attribute mapped to Administrator role                               | N        | `""`                      |
| SAML_ATTRIBUTE_EMAIL           | SAML attribute mapped to email                                            | N        | `""`                      |
| SAML_ATTRIBUTE_GIVENNAME       | SAML attribute mapped to first name                                       | N        | `""`                      |
| SAML_ATTRIBUTE_GROUP           | SAML attribute mapped to groups                                           | N        | `""`                      |
| SAML_ATTRIBUTE_NAME            | SAML attribute mapped to display name                                     | N        | `""`                      |
| SAML_ATTRIBUTE_SURNAME         | SAML attribute mapped to last name                                        | N        | `""`                      |
| SAML_ATTRIBUTE_USERNAME        | SAML attribute mapped to username                                         | N        | `""`                      |
| SAML_CERT                      | Path to SP X.509 certificate                                              | N        | `""`                      |
| SAML_DEBUG                     | Enable SAML debug logging                                                 | N        | `False`                   |
| SAML_ENABLED                   | Enable SAML 2.0 SSO                                                       | N        | `False`                   |
| SAML_GROUP_ADMIN_NAME          | SAML group granting Administrator access                                  | N        | `""`                      |
| SAML_GROUP_TO_ACCOUNT_MAPPING  | Map SAML groups to PowerDNS-Admin accounts                                | N        | `""`                      |
| SAML_IDP_SSO_BINDING           | SAML IdP SSO binding URI                                                  | N        | `""`                      |
| SAML_IDP_ENTITY_ID             | SAML IdP Entity ID                                                        | N        | `""`                      |
| SAML_KEY                       | Path to SP private key                                                    | N        | `""`                      |
| SAML_LOGOUT                    | Enable SAML single logout                                                 | N        | `False`                   |
| SAML_LOGOUT_URL                | SAML IdP single logout URL                                                | N        | `""`                      |
| SAML_METADATA_CACHE_LIFETIME   | Lifetime in seconds for cached SAML metadata                              | N        | `0`                       |
| SAML_METADATA_URL              | SAML IdP metadata URL                                                     | N        | `""`                      |
| SAML_NAMEID_FORMAT             | Requested SAML NameID format                                              | N        | `""`                      |
| SAML_PATH                      | Directory containing SAML configuration                                   | N        | `""`                      |
| SAML_SIGN_REQUEST              | Sign outgoing SAML AuthnRequests                                          | N        | `False`                   |
| SAML_SP_CONTACT_MAIL           | SAML Service Provider technical contact email                             | N        | `""`                      |
| SAML_SP_CONTACT_NAME           | SAML Service Provider technical contact name                              | N        | `""`                      |
| SAML_SP_ENTITY_ID              | SAML Service Provider Entity ID                                           | N        | `""`                      |
| SAML_WANT_MESSAGE_SIGNED       | Require signed SAML responses                                             | N        | `False`                   |
| SECRET_KEY                     | Flask secret key [^1]                                                     | Y        | no default                |
| SESSION_COOKIE_HTTPONLY        | Prevent client-side script access to session cookies                      | N        | `True`                    |
| SESSION_COOKIE_SECURE          | Require HTTPS for session cookies (`True`/`1` by default)                 | N        | `True`                    |
| SIGNUP_ENABLED                 | Allow new user self-registration                                          | N        | `True`                    |
| SQLALCHEMY_DATABASE_URI        | SQLAlchemy URI to connect to database                                     | N        | no default                |
| SQLALCHEMY_TRACK_MODIFICATIONS | Enable SQLAlchemy object modification tracking                            | N        | `False`                   |
| SQLALCHEMY_ENGINE_OPTIONS      | JSON string, e.g. `'{"pool_recycle":600,"echo":1}'` [^2]                  | N        | `{}`                      |

[^1]: Flask secret key (see <https://flask.palletsprojects.com/en/2.2.x/config/#SECRET_KEY> for how to generate).

[^2]: See Flask-SQLAlchemy Documentation for all engine options.
