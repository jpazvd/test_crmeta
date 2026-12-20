"""One GET, with retries for the failures that are worth retrying."""
from __future__ import annotations

import io
import queue
import re
import threading
import time
import urllib.error
import urllib.request
import zipfile

USER_AGENT = "country-groupings-prototype/0.1"

#: Tries per URL, seconds an attempt may wait for the server, and the first
#: pause after a failed attempt. Each pause doubles the one before (15, 30, 60,
#: 120): a blip gets a quick retry, a longer outage a long wait. A URL that
#: fails every attempt takes worst_case_seconds(): 5 x 60 + 225 = 525.
ATTEMPTS = 5
TIMEOUT = 60
PAUSE = 15.0


def pause_before(attempt: int, pause: float = PAUSE) -> float:
    """The pause after failed attempt number `attempt` (1, 2, ...)."""
    return pause * 2 ** (attempt - 1)


def worst_case_seconds(timeout: float = TIMEOUT, attempts: int = ATTEMPTS,
                       pause: float = PAUSE) -> float:
    """How long one URL can take when every attempt fails by timing out."""
    return attempts * timeout + sum(pause_before(a, pause) for a in range(1, attempts))


class FetchError(RuntimeError):
    """The source could not be read."""


class NotFound(FetchError):
    """The address answered 404: nothing is published there."""


def is_zip(body: bytes) -> bool:
    """Whether a body is a whole zip file, as an .xlsx file is: a web page or a cut-off file is not."""
    return zipfile.is_zipfile(io.BytesIO(body))


def glimpse(body: bytes, length: int = 40) -> str:
    """How a body begins, as plain text that is safe in a Markdown table cell."""
    text = " ".join(body[:length].decode("utf-8", "replace").split())
    return re.sub(r"[^A-Za-z0-9 <>!/=.:;,_-]", "?", text)


def get(url: str, timeout: float = TIMEOUT, attempts: int = ATTEMPTS, pause: float = PAUSE,
        headers: dict | None = None, valid=None) -> bytes:
    """The body of `url`.

    A timeout, a connection error, a 429 or a 5xx is tried again. Any other
    HTTP status is an answer, not a hiccup, and raises at once. An empty body
    raises too: no bytes is not a response to parse.

    With `valid` (such as is_zip), a body it refuses is tried again like a
    server error. If every attempt is refused, the error says how the last
    body began. The attempts and pauses are the same, so the worst case is too.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    last = "no attempt made"
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read()
            if not body:
                raise FetchError(f"{url} answered with an empty body")
            if valid is None or valid(body):
                return body
            last = (f"the body ({len(body):,} bytes) is not the file expected; it begins "
                    f"'{glimpse(body)}'")
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise NotFound(f"{url} answered HTTP 404") from exc
            if exc.code != 429 and exc.code < 500:
                raise FetchError(f"{url} answered HTTP {exc.code}") from exc
            last = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = f"{type(exc).__name__}: {getattr(exc, 'reason', exc)}"
        if attempt < attempts:
            time.sleep(pause_before(attempt, pause))
    raise FetchError(f"{url} failed after {attempts} attempts ({last})")


def get_all(urls: list[str], get=get, workers: int = 6,
            return_exceptions: bool = False) -> list:
    """The bodies of `urls`, in the order given, fetched `workers` at a time.

    For a source that asks one API many questions: the source then takes about
    as long as its slowest answer, not the sum of them all. If any URL fails,
    no new one is started and the first failure is raised. With
    `return_exceptions`, every URL is asked and a failure takes the place of
    its body in the list, for a source that can use the answers it did get.

    The threads are daemons, not a ThreadPoolExecutor's. When a source runs
    past its time budget the run gives up on it (see run.py), and threads still
    waiting on the API must not keep the process open at exit. An executor's
    threads would: the interpreter waits for them, queued work included.
    """
    jobs: queue.Queue = queue.Queue()
    for index, url in enumerate(urls):
        jobs.put((index, url))
    bodies: list = [None] * len(urls)
    errors: list[BaseException] = []

    def work() -> None:
        while not errors:
            try:
                index, url = jobs.get_nowait()
            except queue.Empty:
                return
            try:
                bodies[index] = get(url)
            except Exception as exc:
                if not return_exceptions:
                    errors.append(exc)            # raised again below, in the caller
                    return
                bodies[index] = exc
            except BaseException as exc:          # never kept in the list
                errors.append(exc)
                return

    threads = [threading.Thread(target=work, daemon=True)
               for _ in range(max(1, min(workers, len(urls))))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if errors:
        raise errors[0]
    return bodies
