"""One GET, with retries for the failures that are worth retrying."""
from __future__ import annotations

import queue
import threading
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
