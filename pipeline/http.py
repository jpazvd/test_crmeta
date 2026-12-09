"""One GET, with retries for the failures that are worth retrying."""
from __future__ import annotations

import time
import urllib.error
import urllib.request

USER_AGENT = "country-groupings-prototype/0.1"


class FetchError(RuntimeError):
    """The source could not be read."""


class NotFound(FetchError):
    """The address answered 404: nothing is published there."""


def get(url: str, timeout: int = 60, attempts: int = 3, pause: float = 10.0,
        headers: dict | None = None) -> bytes:
    """The body of `url`.

    A timeout, a connection error, a 429 or a 5xx is tried again. Any other
    HTTP status is an answer, not a hiccup, and raises at once. An empty body
    raises too: no bytes is not a response to parse.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    last = "no attempt made"
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read()
            if not body:
                raise FetchError(f"{url} answered with an empty body")
            return body
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise NotFound(f"{url} answered HTTP 404") from exc
            if exc.code != 429 and exc.code < 500:
                raise FetchError(f"{url} answered HTTP {exc.code}") from exc
            last = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = f"{type(exc).__name__}: {getattr(exc, 'reason', exc)}"
        if attempt < attempts:
            time.sleep(pause * attempt)
    raise FetchError(f"{url} failed after {attempts} attempts ({last})")
