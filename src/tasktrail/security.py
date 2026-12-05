from urllib.parse import urlsplit


def safe_next_url(target):
    """Return target if it is a path on this site, otherwise None.

    Used after login, to send people back to the page they asked for. The value
    comes from the address bar, so it must never be trusted.
    """
    if not target:
        return None

    # Backslashes and control characters are used to disguise addresses.
    # Some browsers treat "/\evil.example" like "//evil.example".
    if "\\" in target or any(ord(char) < 32 for char in target):
        return None

    parts = urlsplit(target)

    # A scheme ("https:") or a host ("//evil.example") means another site.
    if parts.scheme or parts.netloc:
        return None

    # It must be an absolute path on this site, and not start with "//".
    if not target.startswith("/") or target.startswith("//"):
        return None

    return target
