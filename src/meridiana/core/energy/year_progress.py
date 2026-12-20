"""Progress of the local hourly calculation, independent of geometry, cached results and Qt."""

from collections.abc import Callable
from dataclasses import dataclass, replace

from meridiana.core.compute import resources


PHASE_COUNT = 4
HOURLY_PHASE = 3  # typical year, horizon, hourly production, PVGIS comparison


class Meter:
    """The whole hourly year as one fraction that only rises: the estimated seconds of the steps done over those
    of all of them. `plan` is [(key, seconds)] in the order of the computation (`year_plan`); reporting on a step
    counts every step before it as done (a step skipped, a second pass not made); a key not in the plan counts
    nothing."""

    def __init__(self, plan: list, tell: Callable[[float], None] | None = None):
        self.steps = {}                     # key -> (seconds before it, its own)
        before = 0.0
        for key, seconds in plan:
            self.steps[key] = (before, seconds)
            before += seconds
        self.total = before or 1.0
        self.tell, self.fraction = tell, 0.0

    def advance(self, key: tuple, share: float = 0.0) -> None:
        if key not in self.steps:
            return
        before, seconds = self.steps[key]
        # never whole: what follows the last step (the window taking the year) is not in the plan
        fraction = min(0.99, (before + seconds * min(1.0, max(0.0, share))) / self.total)
        if fraction > self.fraction:
            self.fraction = fraction
            if self.tell:
                self.tell(fraction)


@dataclass(frozen=True)
class Detail:
    callback: Callable[[int, int, str], None] | None = None
    scope: tuple[str, ...] = ()
    meter: Meter | None = None
    key: tuple = ()                 # the step of the meter's plan reported on

    def within(self, name):
        return replace(self, scope=(*self.scope, name))

    def stage(self, *key):
        """The same listener, reporting on the step of these keys after the ones already given."""
        return replace(self, key=(*self.key, *key))

    def local(self):
        """The same listener for the counts inside a step, which do not move the meter."""
        return replace(self, meter=None)

    def report(self, what, done=0, total=0):
        """Zero total means that this operation has no observable intermediate result."""
        resources.checkpoint()
        if self.meter:
            self.meter.advance(self.key, done / total if total else 0.0)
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
