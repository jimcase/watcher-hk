"""A sentinel that never finishes is never rescheduled.

SentinalDoer only launches one for an AID when there is none outstanding, and clears it once
`done`. A DoDoer is done when its doers are, so anything long-lived among them stops the
watcher from ever polling twice. That happened once already, by putting the mailbox collector
inside the sentinel, and cost a watcher that looked healthy and checked nothing after its
first round.
"""
import inspect

from watopnet.app import watching


def test_a_sentinel_holds_nothing_that_outlives_its_check():
    src = inspect.getsource(watching.Sentinal.__init__)
    assert "MailboxDirector" not in src, (
        "the collector runs forever; inside a sentinel it stops it completing, and "
        "SentinalDoer only reschedules one it has seen finish"
    )
    assert "doers=[doing.doify(self.watch)]" in src


def test_the_collector_lives_with_the_watcher_instead():
    src = inspect.getsource(watching.SentinalDoer.__init__)
    assert "MailboxDirector" in src
    assert "always=True" in src, "it has to outlive the sentinels it serves"


def test_sentinels_are_cleared_once_done():
    src = inspect.getsource(watching.SentinalDoer.recur)
    assert "sentinal.done" in src and "del self.sentinals" in src
