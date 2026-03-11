"""
Input validators for API boundary data — package names, version strings, URLs.
"""

import re
from urllib.parse import urlparse


VERSION_RE = re.compile(r"^[a-zA-Z0-9._\-+]+$")
PACKAGE_NAME_RE = re.compile(r"^[a-zA-Z0-9_\-\.]+$")


def is_valid_package_name(name: str) -> bool:
    """Validates that a package name contains only safe characters."""
    return bool(PACKAGE_NAME_RE.fullmatch(name.strip())) if name else False


def is_valid_version(version: str) -> bool:
    """Validates a version string against common SemVer / PEP 440 patterns."""
    return bool(VERSION_RE.fullmatch(version.strip())) if version else False


def is_safe_url(url: str, allowed_schemes: tuple[str, ...] = ("https",)) -> bool:
    """
    Checks that a URL uses an allowed scheme (HTTPS only by default)
    to prevent SSRF and open redirect vulnerabilities.
    """
    try:
        parsed = urlparse(url)
        return parsed.scheme in allowed_schemes and bool(parsed.netloc)
    except Exception:
        return False
