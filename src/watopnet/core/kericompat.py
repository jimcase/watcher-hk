"""Small adapters over the two keri lines watopnet may be installed against.

keri 1.x and 2.x renamed a couple of database calls without changing what they do. The watcher
only needs a handful of them, so rather than pinning it to one line these pick whichever the
installed keri offers. Each is a rename, not a behaviour change: if that stops being true for
one of these, it belongs in a real branch here rather than in this module.
"""
import inspect

from keri.db import koming

# 1.x calls the dataclass argument `schema`, 2.x calls it `klas`
_KOMER_KLAS_KW = (
    "schema" if "schema" in inspect.signature(koming.Komer.__init__).parameters else "klas"
)


def komer(db, subkey, klas, **kwa):
    """Komer built with whichever keyword this keri gives the dataclass argument."""
    return koming.Komer(db=db, subkey=subkey, **{_KOMER_KLAS_KW: klas}, **kwa)


def topItemIter(sub, keys=b""):
    """Items whose key starts with `keys`.

    2.x spells this getTopItemIter. 1.x spells it getItemIter, whose docstring says the same
    thing: every item in the subdb whose key starts with the given one.
    """
    if hasattr(sub, "getTopItemIter"):
        return sub.getTopItemIter(keys=keys)
    return sub.getItemIter(keys=keys)


def _takes(fn, name):
    try:
        return name in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


from keri.app import habbing as _habbing  # noqa: E402

#: True when the installed keri understands protocol version 2 arguments. 1.x has no such
#: parameter anywhere, because it only ever speaks v1, so the arguments are dropped rather
#: than translated.
KERI_V2 = _takes(_habbing.Habery.setup, "version")


def vkw(**kw):
    """Version keywords, or nothing on a keri that does not take them."""
    return kw if KERI_V2 else {}
