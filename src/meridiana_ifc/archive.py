"""Read the first STEP member without trusting its path, size or compression ratio."""
import shutil
import struct
import zipfile
from pathlib import Path

ARCHIVE_MAX_BYTES = 4 << 30           # above the 1.6 GB IFC benchmark, within a bounded scratch allocation
ARCHIVE_RESERVE_BYTES = 64 << 20      # leave room for other small writes on the scratch volume
ARCHIVE_CHUNK_BYTES = 1 << 20


MAX_MEMBERS = 4096
MAX_INDEX = 8 << 20


def checked_zip(stream):
    """Bound the central directory before ZipFile constructs objects, even for a false count."""
    # Use the same EOCD decoder as ZipFile, including ZIP64 and archives with comments.
    end = zipfile._EndRecData(stream)
    if not end:
        raise ValueError("Missing archive directory")
    _, disk, start, here, total, size, offset, *_ = end
    if disk or start or here != total or total > MAX_MEMBERS or size > MAX_INDEX:
        raise ValueError("Archive index exceeds limits")
    stream.seek(offset)
    remaining = size
    for _ in range(total):
        header = stream.read(46)
        if len(header) != 46 or header[:4] != zipfile.stringCentralDir:
            raise ValueError("Invalid archive index")
        skip = sum(struct.unpack_from("<HHH", header, 28))
        remaining -= 46 + skip
        if remaining < 0:
            raise ValueError("Invalid archive size")
        stream.seek(skip, 1)
    if remaining or stream.tell() not in (end[-1], end[-1] - 76):
        raise ValueError("Ambiguous archive directory")
    return zipfile.ZipFile(stream)


def unpack(path, folder, checkpoint, *, limit=ARCHIVE_MAX_BYTES, chunk=ARCHIVE_CHUNK_BYTES) -> Path:
    """Copy the first IFC member to a fixed name in a directory owned by the reading job."""
    target = Path(folder) / "model.ifc"
    try:
        with Path(path).open("rb") as stream, checked_zip(stream) as zf:
            models = [m for m in zf.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() == ".ifc"]
            if not models:
                raise ValueError("no .ifc file inside the .ifczip")
            if len({m.filename.casefold() for m in models}) != len(models):
                raise ValueError("Ambiguous IFC members")
            member = models[0]
            too_large = "the IFC member exceeds the extraction size limit"
            if member.file_size > limit:
                raise ValueError(too_large)
            free = max(0, shutil.disk_usage(folder).free - ARCHIVE_RESERVE_BYTES)
            remaining = min(limit, free)
            reason = too_large if limit <= free else "not enough free space on the IFC scratch volume"
            if member.file_size > remaining:
                raise ValueError(reason)
            with zf.open(member) as source, target.open("xb") as output:
                while True:
                    checkpoint()
                    data = source.read(min(chunk, remaining + 1))
                    if not data:
                        break
                    if len(data) > remaining:
                        raise ValueError(reason)
                    output.write(data)
                    remaining -= len(data)
    except (zipfile.BadZipFile, OSError) as error:
        raise ValueError(f"not a readable .ifczip: {error}") from None
    return target
