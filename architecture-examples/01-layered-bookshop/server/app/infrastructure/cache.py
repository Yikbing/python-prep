from threading import Lock
from time import monotonic

entries = {}
lock = Lock()

def remember(key, loader, seconds):
    with lock:
        now = monotonic()
        if key in entries and entries[key][0] > now:
            return entries[key][1]
        value = loader()
        entries[key] = (monotonic() + seconds, value)
        return value
