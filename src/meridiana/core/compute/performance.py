"""Memory guarantees and computation-pool imports specific to photovoltaics."""
from meridiana import ENV_PREFIX
from . import memory, resources

SHARES = {"shading": 0.25, "network": 0.10, "images": 0.12, "plan": 0.05, "models": 0.15}
SHARES_ALL = {"shading": 0.35, "network": 0.15, "images": 0.15, "plan": 0.08, "models": 0.20}


def import_energy():
    from meridiana.core.energy import electrical_network  # noqa: F401 - load the computation before its first item


def setup():
    memory.setup(ENV_PREFIX, SHARES, SHARES_ALL, {"tiles": "images"})
    resources.configure_pool(import_energy)
