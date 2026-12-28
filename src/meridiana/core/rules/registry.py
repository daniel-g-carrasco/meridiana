"""Explicit, static profile selection. No process-wide active profile."""

import gzip
import json
from functools import cache, lru_cache
from importlib.resources import files
from meridiana.i18n import _
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from meridiana.core.rules.contracts import RegulatoryProfile
from meridiana.core.rules.profiles.it.profile import ItalianProfile

from meridiana.core.rules.profiles.generic.profile import GenericProfile

from meridiana.core.rules.profiles.pl.profile import PolishProfile

from meridiana.core.rules.profiles import alpine, channel, iberia
from meridiana.core.rules.profiles.national import NationalProfile

_COUNTRIES = (*alpine.COUNTRIES, *channel.COUNTRIES, *iberia.COUNTRIES)
DECLARED_IDS = tuple(sorted(c.id for c in _COUNTRIES))

_PROFILES = {"it": ItalianProfile(), "generic": GenericProfile(), "pl": PolishProfile(),
             **{c.id: NationalProfile(id=c.id, country=c) for c in sorted(_COUNTRIES, key=lambda x: x.id)}}


def get(profile_id: str) -> RegulatoryProfile:
    if not isinstance(profile_id, str) or profile_id not in _PROFILES:
        raise ValueError(f"regulatory_profile: {profile_id!r} is not a registered profile")
    return _PROFILES[profile_id]


def for_project(project) -> RegulatoryProfile:
    return get(project.regulatory_profile)


@cache
def _country_shapes():
    from shapely.geometry import shape
    from shapely.prepared import prep

    resource = files(__package__).joinpath("country_shapes.json.gz")
    with resource.open("rb") as stream, gzip.open(stream, "rt", encoding="utf-8") as data:
        return {key: prep(shape(geometry)) for key, geometry in json.load(data).items()}


@lru_cache(maxsize=256)
def at_site(lat: float, lon: float) -> str:
    """A point on a border, at sea or outside the supported countries gets the standard profile."""
    from shapely.geometry import Point

    point = Point(lon, lat)
    for code, geometry in _country_shapes().items():
        if code in _PROFILES and geometry.contains(point):
            return code
    return "generic"


def names():
    return {key: _(profile.name) for key, profile in _PROFILES.items()}


def validate_timezone(value: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"site.timezone: {value!r} is not text")
    if value:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError(f"site.timezone: {value!r} is not an IANA timezone") from None


def effective_timezone(project) -> str:
    profile = for_project(project)
    value = project.site.timezone
    validate_timezone(value)
    return value or profile.calendar().default_timezone


def identity(project) -> tuple[str, int, str]:
    profile = for_project(project)
    return profile.id, profile.revision, effective_timezone(project)


def legacy_default(section: str, key: str):
    """Compatibility for constructors without a project."""
    return get("it").defaults(section)[key]


def ids() -> tuple[str, ...]:
    return tuple(_PROFILES)
