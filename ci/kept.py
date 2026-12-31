"""The last answer to a question that is slow to ask, and one asking of it at a time.

`ci/splash.py` reads the machine through one of these and `ci/manage.py` the
clones through another, so a page is drawn from what is known and never waits
for all of a slow reading. Everyone who asks meanwhile shares the one under way.
"""

from __future__ import annotations

import threading
import time
from concurrent.futures import Future
from typing import Callable


class Kept:
    """`take` is the question, and `fresh` gives the seconds an answer stands."""

    def __init__(self, take: Callable[[], object], fresh: Callable[[], float]) -> None:
        self.take, self.fresh = take, fresh
        self.lock = threading.Lock()
        self.value: object = None
        self.at: float | None = None
        self.asking: Future | None = None
        self.failed: Exception | None = None

    def age(self) -> float | None:
        """Seconds since the answer was given, or None before the first."""
        return None if self.at is None else time.monotonic() - self.at

    def now(self, wait: float | None = None):
        """An answer that is still fresh, asked for again where it is not. After
        `wait` seconds the last one is given as it stands, or None before the
        first. None waits for as long as it takes. Raises what asking raised."""
        with self.lock:
            if self.failed and wait is not None:        # nobody was waiting for it
                failed, self.failed = self.failed, None
                raise failed
            age = self.age()
            if age is not None and age <= self.fresh():
                return self.value
            if self.asking is None:
                self.asking, self.failed = Future(), None
                threading.Thread(target=self._ask, args=(self.asking,), daemon=True).start()
            asking = self.asking
        try:
            return asking.result(wait)
        except TimeoutError:
            if asking.done():
                raise
            return self.value
        except Exception:
            self.failed = None
            raise

    def _ask(self, asking: Future) -> None:
        try:
            value = self.take()
        except Exception as error:                      # noqa: BLE001
            with self.lock:
                self.asking, self.failed = None, error
            asking.set_exception(error)
            return
        with self.lock:
            self.value, self.at, self.asking = value, time.monotonic(), None
        asking.set_result(value)
