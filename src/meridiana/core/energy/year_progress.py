"""Progress of the local hourly calculation, independent of geometry, cached results and Qt."""

from collections.abc import Callable
from dataclasses import dataclass

from meridiana.core.compute import resources


PHASE_COUNT = 4
HOURLY_PHASE = 3  # typical year, horizon, hourly production, PVGIS comparison


@dataclass(frozen=True)
class Detail:
    callback: Callable[[int, int, str], None] | None = None
    scope: tuple[str, ...] = ()

    def within(self, name):
        return Detail(self.callback, (*self.scope, name))

    def report(self, what, done=0, total=0):
        """Zero total means that this operation has no observable intermediate result."""
        resources.checkpoint()
        if self.callback:
            self.callback(done, total, " · ".join((*self.scope, what)))

    def counted(self, what, units):
        """Advance only after the caller has finished the yielded unit, including a skipped one."""
        total = len(units)
        self.report(what, 0, total)
        for done, unit in enumerate(units, 1):
            yield unit
            self.report(what, done, total)


QUIET = Detail()
