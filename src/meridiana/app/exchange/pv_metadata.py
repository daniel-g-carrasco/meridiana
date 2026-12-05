"""Revision and preservation rules shared by PV import and export."""
from meridiana.data import pv_json
from meridiana.i18n import _

NAMESPACE = "https://danielgrasso.com/meridiana/extensions/pv-variant-export"
RESOURCE = "pv_exchange"
DOMAINS = {
    "label": ("label",),
    "geometry": ("tables", "modules"),
    "topology": ("inverters", "mppts", "strings"),
    "catalog": ("moduleModels", "inverterModels"),
    "site": ("site",),
    "results": ("results",),
}
CORE = {"coreVersion", "projectId", "variantId", *(key for fields in DOMAINS.values() for key in fields)}
REQUIRED = CORE - {"results"}


def revision(project, core):
    return pv_json.digest({**{key: core[key] for key in REQUIRED},
                           "nativeStrings": project.energy.get("strings"),
                           "nativeInverters": project.energy.get("inverters")})


def fingerprints(core):
    return {domain: pv_json.digest({key: core[key] for key in fields if key in core})
            for domain, fields in DOMAINS.items()}


def saved(project):
    return project.resources.get(RESOURCE, {}).get(project.variant, {})


def restore(project, data, hashes):
    """Carry the original JSON and verify its declared dependencies against the exported revision."""
    stored = saved(project)
    if not stored:
        return
    extensions, results = pv_json.loads(stored["extensions"]), pv_json.loads(stored["results"])
    if results:
        data["results"] = results
        data["extensions"][NAMESPACE]["payload"]["historicalResults"] = sorted(results)
        hashes["results"] = pv_json.digest({"results": results})
    for uri, extension in extensions.items():
        for domain in extension["dependsOn"]:
            if stored["domains"].get(domain) != hashes[domain]:
                raise ValueError(_("Extension {uri} depends on {domain}, which changed since import.").format(
                    uri=uri, domain=domain))
    data["extensions"].update(extensions)
