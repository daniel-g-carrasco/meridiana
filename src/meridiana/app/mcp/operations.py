"""Bound synchronous read work without keeping a consent prompt in the work queue."""
import threading
import time

import anyio

from .contracts import AccessError


class Budget:
    def __init__(self, owner, seconds=5, *, deadline=None):
        self.owner = owner
        self.deadline = deadline if deadline is not None else time.monotonic() + seconds

    def extend(self, seconds):
        self.deadline += seconds

    async def call(self, function, *args):
        owner = self.owner
        with owner.work_lock:
            if owner.active >= 8:
                raise AccessError("busy")
            owner.active += 1
        job = {"started": False, "released": False}

        def release():
            with owner.work_lock:
                if not job["released"]:
                    owner.active -= 1
                    job["released"] = True

        def work():
            with owner.work_lock:
                if job["released"]:
                    return None
                job["started"] = True
            try:
                return function(*args)
            finally:
                release()

        try:
            # AnyIO workers are daemon threads. Abandoned reads cannot keep the stdio process alive.
            with anyio.fail_after(max(0, self.deadline - time.monotonic())):
                return await anyio.to_thread.run_sync(work, abandon_on_cancel=True)
        except TimeoutError as error:
            raise AccessError("operation_timeout") from error
        finally:
            with owner.work_lock:
                if not job["started"]:
                    release()


def work_lock():
    return threading.RLock()
