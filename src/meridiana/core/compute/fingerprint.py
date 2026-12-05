# SPDX-License-Identifier: GPL-3.0-or-later
"""A digest of what a result is made of, for the keys of the caches: the caches of a computation kept from one run
to the next answer for the content of their inputs, not for an object or a moment."""

from __future__ import annotations


def fingerprint(*things) -> bytes:
    """A digest of everything in `things`, followed into dataclasses, objects, containers and NumPy arrays by
    content. Two equal contents give the same digest; a content written in another order (a dict filled otherwise)
    may give another, which only costs a computation again."""
    import hashlib
    h = hashlib.blake2b(digest_size=20)
    _feed(h, things, set())
    return h.digest()


def _feed(h, x, path: set) -> None:
    import dataclasses
    kind = type(x)
    h.update(kind.__qualname__.encode())
    if x is None or kind in (bool, int, float, complex, str):
        h.update(repr(x).encode())
        h.update(b"\x00")
        return
    if isinstance(x, (bytes, bytearray, memoryview)):
        h.update(len(x).to_bytes(8, "little"))
        h.update(x)
        return
    try:
        import numpy as np
    except ImportError:                     # an app without NumPy: its arrays are not there either
        np = None
    if np is not None and isinstance(x, np.ndarray):
        h.update(str(x.dtype).encode())
        h.update(repr(x.shape).encode())
        if x.dtype == object:
            for item in x.ravel():
                _feed(h, item, path)
        else:
            h.update(np.ascontiguousarray(x).data)
        return
    if np is not None and isinstance(x, np.generic):
        h.update(repr(x.item()).encode())
        return
    if id(x) in path:                       # a cycle: said, not followed
        h.update(b"<cycle>")
        return
    path.add(id(x))
    try:
        if isinstance(x, (list, tuple)):
            h.update(len(x).to_bytes(8, "little"))
            for item in x:
                _feed(h, item, path)
        elif isinstance(x, dict):
            h.update(len(x).to_bytes(8, "little"))
            for k, v in x.items():
                _feed(h, k, path)
                _feed(h, v, path)
        elif isinstance(x, (set, frozenset)):
            h.update(len(x).to_bytes(8, "little"))
            for digest in sorted(fingerprint(item) for item in x):
                h.update(digest)
        elif dataclasses.is_dataclass(x) and not isinstance(x, type):
            for f in dataclasses.fields(x):
                h.update(f.name.encode())
                _feed(h, getattr(x, f.name, None), path)
        elif hasattr(x, "__dict__") and not callable(x):
            _feed(h, vars(x), path)
            for name in getattr(kind, "__slots__", ()):
                _feed(h, getattr(x, name, None), path)
        elif hasattr(kind, "__slots__"):
            for name in kind.__slots__:
                _feed(h, getattr(x, name, None), path)
        elif callable(x):
            h.update(getattr(x, "__module__", "").encode() + getattr(x, "__qualname__", repr(kind)).encode())
        else:
            import pickle
            h.update(pickle.dumps(x, protocol=5))
    finally:
        path.discard(id(x))
