import ipaddress
import json
import logging
import re
from collections.abc import Iterable
from contextlib import suppress
from urllib.parse import urlparse

import idna
import requests

# ``distutils`` was removed from the standard library in Python 3.12 and is
# only still importable while the setuptools shim happens to be installed.
# These two helpers replace the pieces of it this project used.

_TRUE_STRINGS = frozenset(("y", "yes", "t", "true", "on", "1"))
_FALSE_STRINGS = frozenset(("n", "no", "f", "false", "off", "0"))
logger = logging.getLogger(__name__)


def strtobool(value):
    """Convert a truthy/falsy string to 1 or 0.

    Drop-in replacement for the removed ``distutils.util.strtobool``: the same
    vocabulary is accepted and anything else raises ``ValueError``.
    """
    if isinstance(value, bool):
        return int(value)

    normalized = str(value).strip().lower()
    if normalized in _TRUE_STRINGS:
        return 1
    if normalized in _FALSE_STRINGS:
        return 0
    raise ValueError("invalid truth value {0!r}".format(value))


def version_tuple(version):
    """Return a comparable tuple of the leading numeric parts of a version.

    Replaces ``distutils.version.StrictVersion`` for the simple "is the PDNS
    API at least X" checks made here. Unlike ``StrictVersion`` it tolerates
    pre-release or vendor suffixes (``4.9.0-alpha1``, ``4.7.3-1ubuntu2``)
    instead of raising, and missing components compare as zero so that
    ``4.1`` and ``4.1.0`` are equal.
    """
    parts = []
    for chunk in re.split(r"[.\-_+~]", str(version).strip()):
        match = re.match(r"^(\d+)", chunk)
        if not match:
            break
        parts.append(int(match.group(1)))
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def auth_from_url(url):
    auth = None
    parsed_url = urlparse(url).netloc
    if "@" in parsed_url:
        auth = parsed_url.split("@")[0].split(":")
        auth = requests.auth.HTTPBasicAuth(auth[0], auth[1])
    return auth


def fetch_remote(
    remote_url, method="GET", data=None, accept=None, params=None, timeout=None, headers=None, verify=True
):
    if data is not None and not isinstance(data, str):
        data = json.dumps(data)

    verify = bool(verify)  # enforce type boolean

    our_headers = {"user-agent": "powerdnsadmin/0", "pragma": "no-cache", "cache-control": "no-cache"}
    if accept is not None:
        our_headers["accept"] = accept
    if headers is not None:
        our_headers.update(headers)

    r = requests.request(
        method,
        remote_url,
        headers=our_headers,
        verify=verify,
        auth=auth_from_url(remote_url),
        timeout=timeout,
        data=data,
        params=params,
    )
    logger.debug(
        'Querying remote server "%s" (%s) finished with code %s (took %ss)',
        remote_url,
        method,
        r.status_code,
        r.elapsed.total_seconds(),
    )
    try:
        if r.status_code not in (200, 201, 204, 400, 409, 422):
            r.raise_for_status()
    except Exception as err:
        msg = "Returned status {0} and content {1}".format(r.status_code, r.text)
        raise RuntimeError("Error while fetching {0}. {1}".format(remote_url, msg)) from err

    return r


def fetch_json(remote_url, method="GET", data=None, params=None, headers=None, timeout=None, verify=True):
    r = fetch_remote(
        remote_url,
        method=method,
        data=data,
        params=params,
        headers=headers,
        timeout=timeout,
        verify=verify,
        accept="application/json; q=1",
    )

    if method == "DELETE":
        return True

    if r.status_code == 204:
        return {}
    elif r.status_code == 409:
        return {"error": "Resource already exists or conflict", "http_code": r.status_code}

    content_type = r.headers.get("content-type", "")
    if "json" not in content_type:
        raise RuntimeError("Error while fetching {0}: unexpected content-type {1}".format(remote_url, content_type))

    # don't use r.json here, as it will read from r.text, which will trigger
    # content encoding auto-detection in almost all cases, WHICH IS EXTREMELY
    # SLOOOOOOOOOOOOOOOOOOOOOOW. just don't.
    data = None
    try:
        data = json.loads(r.content.decode("utf-8"))
    except UnicodeDecodeError:
        # If the decoding fails, switch to slower but probably working .json()
        logger.warning("UTF-8 content.decode failed, switching to slower .json method")
        data = r.json()
    except Exception as e:
        raise RuntimeError("Error while loading JSON data from {0}".format(remote_url)) from e
    return data


def display_record_name(data):
    record_name, domain_name = data
    if record_name == domain_name:
        return "@"
    else:
        return re.sub(r"\.{}$".format(domain_name), "", record_name)


def display_master_name(data):
    """
    input data: "[u'127.0.0.1', u'8.8.8.8']"
    """
    if not data:
        return ""
    matches = re.findall(r"\'(.+?)\'", str(data))
    return ", ".join(matches)


def format_zone_type(data):
    """Formats the given zone type for modern social standards."""
    data = str(data).lower()
    if data == "master":
        data = "primary"
    elif data == "slave":
        data = "secondary"
    return data.title()


def display_time(amount, units="s", remove_seconds=True):
    """
    Convert timestamp to normal time format
    """
    amount = int(amount)
    INTERVALS = [
        (lambda mlsec: divmod(mlsec, 1000), "ms"),
        (lambda seconds: divmod(seconds, 60), "s"),
        (lambda minutes: divmod(minutes, 60), "m"),
        (lambda hours: divmod(hours, 24), "h"),
        (lambda days: divmod(days, 7), "D"),
        (lambda weeks: divmod(weeks, 4), "W"),
        (lambda years: divmod(years, 12), "M"),
        (lambda decades: divmod(decades, 10), "Y"),
    ]

    index_start = 0
    for idx, (_, unit) in enumerate(INTERVALS):
        if unit == units:
            index_start = idx
            break

    amount_abrev = []
    last_index = 0
    amount_temp = amount
    for index, (formula, abrev) in enumerate(INTERVALS[index_start : len(INTERVALS)]):
        divmod_result = formula(amount_temp)
        amount_temp = divmod_result[0]
        amount_abrev.append((divmod_result[1], abrev))
        if divmod_result[1] > 0:
            last_index = index
    amount_abrev_partial = amount_abrev[0 : last_index + 1]
    amount_abrev_partial.reverse()

    final_string = ""
    for amount, abrev in amount_abrev_partial:
        final_string += str(amount) + abrev + " "

    if remove_seconds and "m" in final_string:
        final_string = final_string[: final_string.rfind(" ")]
        return final_string[: final_string.rfind(" ")]

    return final_string


def pdns_api_extended_uri(version):
    """
    Check the pdns version
    """
    if version_tuple(version) >= version_tuple("4.0.0"):
        return "api/v1"
    else:
        return ""


def display_setting_state(value):
    if value == 1:
        return "ON"
    elif value == 0:
        return "OFF"
    else:
        return "UNKNOWN"


def validate_ipaddress(address):
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        pass
    else:
        if isinstance(ip, (ipaddress.IPv4Address, ipaddress.IPv6Address)):
            return [ip]
    return []


def pretty_json(data):
    return json.dumps(data, sort_keys=True, indent=4)


def ensure_list(value):
    if not value:
        value = []
    elif not isinstance(value, Iterable) or isinstance(value, str):
        value = [value]

    yield from value


def pretty_domain_name(domain_name):
    """Decode IDN labels for display, preserving DNS-specific labels and trailing dots."""
    if not domain_name:
        return domain_name

    labels = domain_name.split(".")
    for index, label in enumerate(labels):
        if label.lower().startswith("xn--"):
            with suppress(idna.IDNAError):
                labels[index] = idna.decode(label)
    return ".".join(labels)


def to_idna(value, action):
    splits = value.split(".")
    result = []
    if action == "encode":
        for split in splits:
            try:
                # Try encoding to idna
                if not split.startswith("_") and not split.startswith("-"):
                    result.append(idna.encode(split).decode())
                else:
                    result.append(split)
            except idna.IDNAError:
                result.append(split)
    elif action == "decode":
        for split in splits:
            if not split.startswith("_") and not split.startswith("--"):
                result.append(idna.decode(split))
            else:
                result.append(split)
    else:
        raise ValueError("No valid action received")
    return ".".join(result)


def format_datetime(value, format_str="%Y-%m-%d %I:%M %p"):
    """Format a date time to (Default): YYYY-MM-DD HH:MM P"""
    if value is None:
        return ""
    return value.strftime(format_str)
