"""An answer that is slow to give is asked for once, and nobody has to wait for it."""

import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import kept  # noqa: E402


class Slow:
    """A question answered when the test says so."""

    def __init__(self):
        self.asked, self.go, self.answer = 0, threading.Event(), "first"

    def __call__(self):
        self.asked += 1
        assert self.go.wait(10)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


def finished(one):
    """The asking under way, once it has ended."""
    if asking := one.asking:
        asking.exception(10)


def test_the_first_answer_is_not_waited_for_and_is_asked_for_once():
    """Mutation: ask in the caller's own thread, or once for each caller."""
    slow = Slow()
    one = kept.Kept(slow, lambda: 60)
    assert one.now(wait=0) is None and one.now(wait=0) is None and one.age() is None
    slow.go.set()
    assert one.now() == "first" and one.now(wait=0) == "first"
    assert slow.asked == 1


def test_an_old_answer_is_given_while_a_new_one_is_asked_for():
    """Mutation: return None, or wait, where there is an older answer."""
    slow = Slow()
    one = kept.Kept(slow, lambda: -1)
    slow.go.set()
    assert one.now() == "first"
    slow.go.clear()
    slow.answer = "second"
    assert one.now(wait=0) == "first"
    slow.go.set()
    assert one.now() == "second"


def test_a_first_asking_that_fails_is_said_once_and_asked_again():
    """Mutation: drop `failed`, and a page says for ever that it is reading."""
    slow = Slow()
    slow.answer = OSError("no")
    one = kept.Kept(slow, lambda: 60)
    assert one.now(wait=0) is None
    slow.go.set()
    finished(one)
    with pytest.raises(OSError):
        one.now(wait=0)
    slow.answer = "well"
    assert one.now() == "well" and slow.asked == 2


def test_one_who_waits_is_told_what_failed():
    slow = Slow()
    slow.answer = OSError("no")
    slow.go.set()
    with pytest.raises(OSError):
        kept.Kept(slow, lambda: 60).now()
