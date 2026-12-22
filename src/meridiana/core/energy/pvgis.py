"""PVGIS as a second opinion: its own estimate of the yearly production of one plane (the PVcalc service),
to set beside Meridiana's. PVGIS models the module with its own empirical model and puts every system loss
in one figure, so the two never agree to the kWh: a difference of a few percent is the difference of the
models, a larger one is a sign to look at the inputs. PVGIS uses the same azimuth convention as the CEI
82-25 (from South, positive towards West).

PVGIS is asked for the crystalline-silicon technology of its 2025 model (pvtechchoice=crystSi2025) and for
the horizon only when the project's loss chain applies it (usehorizon follows Losses.use_horizon), so that
the two estimates see the same sky. PVGIS averages the years of its radiation database (2005-2023 for
SARAH3), Meridiana computes the typical year."""

from __future__ import annotations

import json
from dataclasses import dataclass

from .pedigree import Source


@dataclass
class PVGISEstimate:
    yearly_kwh: float
    monthly_kwh: list[float]
    loss_pct: float
    source: Source


def params_of(lat: float, lon: float, peak_kw: float, tilt: float, azimuth: float, loss_pct: float,
              building: bool = False, horizon: bool = True) -> dict:
    """The query of the PVcalc service; its values also name the cache file."""
    return {"lat": f"{lat:.5f}", "lon": f"{lon:.5f}", "peakpower": f"{peak_kw:.3f}", "loss": f"{loss_pct:.2f}",
            "angle": f"{tilt:.1f}", "aspect": f"{azimuth:.1f}", "mountingplace": "building" if building else "free",
            "pvtechchoice": "crystSi2025", "usehorizon": 1 if horizon else 0, "outputformat": "json"}


def as_json(estimate: PVGISEstimate) -> str:
    return json.dumps({"yearly_kwh": estimate.yearly_kwh, "monthly_kwh": estimate.monthly_kwh})
