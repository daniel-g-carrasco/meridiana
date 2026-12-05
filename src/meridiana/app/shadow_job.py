"""The shadows on the plan (view/plan_shadows.py) as a job of the mechanism (R598, R731 action 13): before, a QRunnable
of the window that held the interpreter while shapely joined the solids' shadows. In the layout's process; a new
request takes the place of the one in hand (the job's slot), as the plan asks again after each change of the project
or of the sun; the bar shows its row only when it lasts (Theme.motion.SIGN)."""

from __future__ import annotations

from meridiana.app import layout_job
from meridiana.app.work.job import Kind
from meridiana.i18n import N_

KIND = Kind(name="plan_shadows", title=N_("Shadows on the plan"), run="meridiana.app.shadow_job:run", where="process",
            keep_warm=layout_job.SESSION, low_priority=layout_job.KIND.low_priority, on_change="finish", topics=(),
            settle=0.0, home=layout_job.KIND.name)


def request(photo, options: dict) -> dict:
    """`options`: azimuth, elevation and height of the sun's projection (view/plan_shadows.shadow_paths)."""
    return {"photo": photo, "options": dict(options)}


def run(request: dict, ctx):
    from meridiana.app.session import project_from
    from meridiana.app.view.plan_shadows import shadow_paths
    return shadow_paths(project_from(request["photo"]), **request["options"])
