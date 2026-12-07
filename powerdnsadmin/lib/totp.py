"""Shared-secret policy and TOTP helpers.

pyotp 2.12+ enforces NIST SP 800-63B-4 (>= 112-bit decoded secret) when
constructing ``pyotp.TOTP``, whereas earlier releases of this application
enrolled 80-bit (16-character Base32) secrets and older environments (such as
pyotp 2.10) do not enforce the bit floor in ``pyotp.OTP`` itself.
This module explicitly enforces ``STRICT_TOTP_MIN_BITS`` on all new write
paths while keeping legacy 80-bit verification functional via ``LegacyTOTP``.
"""

import base64
import time

import pyotp

# Width of ``User.otp_secret`` and ``User.otp_pending_secret``.
OTP_SECRET_MAX_LENGTH = 64
STRICT_TOTP_MIN_BITS = getattr(pyotp.OTP, "min_secret_length_bits", 112)


def decoded_secret_bits(secret):
    """Return decoded bit length of a Base32 secret, or ``None`` if invalid."""
    if not secret or not isinstance(secret, str):
        return None
    padded = secret.strip()
    missing_padding = len(padded) % 8
    if missing_padding:
        padded += "=" * (8 - missing_padding)
    try:
        return len(base64.b32decode(padded, casefold=True)) * 8
    except ValueError:
        return None


def secret_is_legacy_length(secret):
    """Return whether an enrolled secret sits below the strict bit floor."""
    bits = decoded_secret_bits(secret)
    return bits is not None and bits < STRICT_TOTP_MIN_BITS


class LegacyTOTP(pyotp.TOTP):
    """TOTP handler that accepts already-enrolled 80-bit legacy secrets."""

    min_secret_length_bits = 80


def secret_meets_enrollment_policy(secret):
    """Validate Base32 encoding, max column width, and >= 112-bit entropy."""
    if not secret or not isinstance(secret, str) or len(secret) > OTP_SECRET_MAX_LENGTH:
        return False
    bits = decoded_secret_bits(secret)
    if bits is None or bits < STRICT_TOTP_MIN_BITS:
        return False
    try:
        pyotp.TOTP(secret)
    except ValueError:
        return False
    return True


def totp_matching_timecode(secret, token):
    """Return the matched TOTP time step within +-1 window, or ``None``."""
    if not secret or token is None:
        return None
    try:
        totp = LegacyTOTP(secret)
    except (TypeError, ValueError):
        return None

    current_timecode = int(time.time()) // totp.interval
    for offset in (0, -1, 1):
        candidate_timecode = current_timecode + offset
        candidate = totp.at(candidate_timecode * totp.interval)
        if pyotp.utils.strings_equal(str(token).strip(), candidate):
            return candidate_timecode
    return None
