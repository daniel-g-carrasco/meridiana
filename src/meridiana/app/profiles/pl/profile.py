"""Polish regulatory evidence for reports and Meridio."""
from dataclasses import dataclass

from meridiana.app.profiles.declared import DeclaredAppProfile


@dataclass(frozen=True)
class PolishAppProfile(DeclaredAppProfile):
    id: str = "pl"
