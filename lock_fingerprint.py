#!/usr/bin/env python3
"""
Termux Lock - shared fingerprint helpers.

Used by setup-lock.py, termux-lock.py and termux-lock-config.py so the
fingerprint logic lives in exactly one place.

termux-fingerprint always shows the Android fingerprint prompt, so every
call here is a real scan. That means "detection" can only be trusted when
the user actually touches the sensor, and a timeout is NOT proof that the
device has no fingerprint hardware.

scan() returns a dict:

    {
        "status":          one of the STATUS values below,
        "message":         short human readable text,
        "failed_attempts": int,
        "errors":          raw error list from termux-fingerprint
    }

STATUS values
    success       fingerprint matched
    failed        prompt shown, finger did not match (too many wrong scans)
    cancelled     user dismissed the prompt (e.g. pressed Cancel)
    lockout       Android temporarily/permanently locked the sensor
    no_hardware   device has no fingerprint sensor
    not_enrolled  sensor exists but no fingerprint is registered
    unavailable   sensor busy / not usable right now
    timeout       nobody touched the sensor in time (inconclusive)
    no_command    termux-fingerprint is not installed
    error         unreadable / unexpected output (inconclusive)
"""

import json
import shutil
import subprocess


SCAN_TITLE = "Termux Lock"
SCAN_TIMEOUT = 20

# Statuses that tell us something definite about the device.
# timeout / unavailable / error are inconclusive: callers should keep
# their previously saved fingerprint flags instead of overwriting them.
CONCLUSIVE = {
    "success",
    "failed",
    "cancelled",
    "lockout",
    "no_hardware",
    "not_enrolled",
    "no_command",
}

MESSAGES = {
    "success":      "Fingerprint verified.",
    "failed":       "Fingerprint not recognised.",
    "cancelled":    "Fingerprint scan cancelled.",
    "lockout":      "Fingerprint sensor is locked by Android. "
                    "Try again later or use your password.",
    "no_hardware":  "No fingerprint hardware available.",
    "not_enrolled": "No fingerprint enrolled. "
                    "Add one in Android Settings first.",
    "unavailable":  "Fingerprint sensor is busy or unavailable right now.",
    "timeout":      "No response. Touch the sensor when the prompt "
                    "appears (also check that the Termux:API app "
                    "is installed).",
    "no_command":   "termux-fingerprint not found. "
                    "Run: pkg install termux-api",
    "error":        "Could not read the fingerprint result. "
                    "Check the Termux:API app and its permissions.",
}


def _result(status, parsed=None):

    parsed = parsed or {}

    return {
        "status": status,
        "message": MESSAGES.get(status, MESSAGES["error"]),
        "failed_attempts": parsed.get("failed_attempts", 0),
        "errors": parsed.get("errors", []),
    }


def _run(extra_args, timeout):

    return subprocess.run(
        ["termux-fingerprint"] + extra_args,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _parse(stdout):

    try:
        data = json.loads((stdout or "").strip())
    except (ValueError, TypeError):
        return None

    return data if isinstance(data, dict) else None


def _classify(parsed):

    errors = [
        str(e).upper()
        for e in parsed.get("errors", [])
    ]

    auth = str(parsed.get("auth_result", "")).upper()

    def has(*keys):
        return any(k in e for e in errors for k in keys)

    if auth == "AUTH_RESULT_SUCCESS":
        return _result("success", parsed)

    if has("NO_HARDWARE", "HW_NOT_PRESENT"):
        return _result("no_hardware", parsed)

    if has("NO_ENROLLED", "NOT_ENROLLED", "NONE_ENROLLED"):
        return _result("not_enrolled", parsed)

    if has("LOCKOUT"):
        return _result("lockout", parsed)

    if has("CANCEL"):
        return _result("cancelled", parsed)

    if has("TIMEOUT"):
        return _result("timeout", parsed)

    if has("UNAVAILABLE", "UNABLE_TO_PROCESS"):
        return _result("unavailable", parsed)

    if auth == "AUTH_RESULT_FAILURE":
        return _result("failed", parsed)

    if errors:
        return _result("error", parsed)

    # Prompt finished without success and without a known error
    return _result("failed", parsed)


def scan(description="Touch the sensor to unlock", timeout=SCAN_TIMEOUT):
    """Show the Android fingerprint prompt once and classify the result."""

    if shutil.which("termux-fingerprint") is None:
        return _result("no_command")

    try:

        proc = _run(
            ["-t", SCAN_TITLE, "-d", description],
            timeout
        )

        parsed = _parse(proc.stdout)

        # Older Termux:API versions may reject -t / -d.
        # Retry once without options.
        if parsed is None:
            proc = _run([], timeout)
            parsed = _parse(proc.stdout)

    except subprocess.TimeoutExpired:
        return _result("timeout")

    except OSError:
        return _result("error")

    if parsed is None:
        return _result("error")

    return _classify(parsed)


def detect_fingerprint(description="Touch the sensor to check fingerprint"):
    """
    Check the device by performing one real scan.

    Keeps the old return keys (fingerprint_supported / _working /
    _enrolled / use_fingerprint) so existing lock data keeps working,
    and adds:

        status     - scan status (see module docstring)
        message    - human readable explanation
        verified   - True only if a finger was actually matched
        conclusive - False if the result says nothing reliable
                     (timeout, busy sensor, unreadable output)
    """

    r = scan(description)
    status = r["status"]

    supported = False
    working = False
    enrolled = False

    if status in ("success", "failed", "cancelled", "lockout"):
        # The prompt reached the user, so hardware works and a
        # fingerprint is enrolled.
        supported = working = enrolled = True

    elif status == "not_enrolled":
        supported = working = True

    elif status == "unavailable":
        supported = True

    return {
        "fingerprint_supported": supported,
        "fingerprint_working": working,
        "fingerprint_enrolled": enrolled,
        "use_fingerprint": False,
        "status": status,
        "message": r["message"],
        "verified": status == "success",
        "conclusive": status in CONCLUSIVE,
    }
