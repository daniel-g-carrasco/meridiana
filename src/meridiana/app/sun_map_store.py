"""Display geometry of a validated sun-map plan. Scientific results keep their original per-surface keys."""

import json

import numpy as np

from meridiana.app import sun_map_image
from meridiana.app.platform import log
from meridiana.app.work import store
from meridiana.app.work.job import mine
from meridiana.core.compute import resources


def raster_of(folder, contour, shape, masks):
    """The exact clipping and hatching indices, shared by different days and light quantities."""
    k = sun_map_image.pixels_per_tile(*shape)
    size = tuple(k * n for n in shape)
    key = resources.fingerprint("sun-map-raster-1", sun_map_image.HATCH, k, contour, masks["inside"], masks["under"])
    arrays = store.read(folder, key)
    names = ("clear", "edge", "lines")
    if arrays is not None and all(name in arrays for name in (*names, "alpha")):
        limit = size[0] * size[1]
        if (all(a.dtype == np.int32 and a.ndim == 1 and a.min(initial=0) >= 0 and a.max(initial=-1) < limit
                for a in (arrays[name] for name in names))
                and arrays["alpha"].dtype == np.uint8 and arrays["edge"].shape == arrays["alpha"].shape):
            return dict(arrays, k=k, size=size)
    raster = sun_map_image.raster(contour, shape, masks["inside"], masks["under"], k)
    try:
        store.write(folder, key, {name: raster[name] for name in (*names, "alpha")})
    except OSError as error:
        log.complain("The raster of the sun map could not be kept", error)
    return raster


def save(folder, key, plan, parts):
    # Keep the masks separately from JSON, packed to one bit per tile. The display outline in the plan is
    # float32; the rasterizer uses the original double-precision contour.
    entries, arrays = [], {}
    for i, (surface, part) in enumerate(zip(plan["surfaces"], parts, strict=True)):
        entries.append(dict(surface, key=surface["key"].hex(), outline=part.surface.outline.tolist(),
                            weight=part.weight))
        arrays[f"inside{i}"] = np.packbits(part.fine.inside)
        arrays[f"under{i}"] = np.packbits(part.fine.under)
    head = dict(plan, id=plan["id"].hex(), modules=plan["modules"].hex() if plan["modules"] else None, surfaces=entries)
    arrays["header"] = np.frombuffer(json.dumps(head, separators=(",", ":")).encode(), dtype=np.uint8)
    try:
        store.write(folder, key, arrays)
    except OSError as error:
        log.complain("The drawing plan of the sun map could not be kept", error)


def replay(folder, key, have, ctx, counts):
    """Use the ordinary cache for values. A missing index, level or module table falls back to normal planning."""
    from meridiana.app import irradiance_job as job
    found = store.read(folder, key)
    if found is None:
        return False
    try:
        plan = json.loads(found["header"].tobytes())
        plan["id"] = bytes.fromhex(plan["id"])
        plan["day"] = tuple(plan["day"])
        modules = plan["modules"] = bytes.fromhex(plan["modules"]) if plan["modules"] else None
        entries = plan["surfaces"]
        weights, outlines = [], []
        for s in entries:
            weights.append(s.pop("weight"))
            outlines.append(np.asarray(s["outline"], dtype=float))
            s.update(outline=outlines[-1].astype(np.float32), key=bytes.fromhex(s["key"]))
            s["grid"]["shape"] = tuple(s["grid"]["shape"])
            s["ring"] = [tuple(point) for point in s["ring"]]
            for axis in ("normal", "u", "v"):
                s[axis] = tuple(s[axis])
        own = mine(list(range(len(entries))), ctx.share, weight=weights.__getitem__)
        # Check all keys in our share before announcing the plan. A cache trimmed between this check and a
        # read can still be recovered by the normal path; it publishes the same keys.
        wanted = [entries[i]["key"] for i in own]
        if ctx.share[0] == ctx.share[1] - 1 and modules:
            wanted.append(modules)
        if any(k not in have and not store.path(folder, k).is_file() for k in wanted):
            return False
        ctx.partial(job.PLAN, plan)
        for n, i in enumerate(own):
            ctx.checkpoint()
            s = entries[i]
            if s["key"] in have:
                counts["skipped"] += 1
                continue
            values = store.read(folder, s["key"])
            head = s["grid"]
            shape = tuple(head["shape"])
            if values is None or any(np.shape(values[q]) != shape for q in ("year", "loss", "hours")):
                return False
            size = shape[0] * shape[1]
            masks = {}
            for name in ("inside", "under"):
                packed = found[f"{name}{i}"]
                if packed.dtype != np.uint8 or packed.size != (size + 7) // 8:
                    return False
                masks[name] = np.unpackbits(packed, count=size).view(bool).reshape(shape)
            level = job.display_level(s["id"], s["key"], head, outlines[i], masks, values, fine=True, stored=True,
                                      folder=folder)
            ctx.partial(s["id"], level)
            ctx.progress(n + 1, len(own), job.FINEST)
            counts["stored"] += 1
        if modules and modules not in have and ctx.share[0] == ctx.share[1] - 1:
            data = store.read(folder, modules)
            arrays = job._modules_from(data) if data is not None else None
            if arrays is None:
                return False
            ctx.partial(job.MODULES, {"key": modules, "arrays": arrays, "stored": True})
            counts["modules"] = len(arrays)
    except (KeyError, IndexError, ValueError, TypeError, OverflowError) as error:
        log.complain("The drawing plan of the sun map could not be read", error)
        return False
    return True
