"""Bounded BCFZIP 2.1 exchange. Never extract members or resolve external references.

https://github.com/buildingSMART/BCF-XML/tree/v2.1/Schemas
"""
from __future__ import annotations

import io
import re
import zipfile
import zlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4
from xml.etree import ElementTree as ET

from PIL import Image

from . import archive as containers, bcf_view

_LIMIT = 64 * 1024**2
_MEMBER = 16 * 1024**2
_PRIVATE = re.compile(r"""(?i)file:|[a-z]:[\\/]|\\\\|(?:^|[\s(='"<])(?:~?/|\.{1,2}[\\/])""")
_FIELDS = ("Title", "Priority", "Index", "Labels", "CreationDate", "CreationAuthor",
           "ModifiedDate", "ModifiedAuthor", "DueDate", "AssignedTo", "Stage", "Description")


def _require(ok):
    if not ok:
        raise ValueError("Invalid BCF 2.1")


def _id(value):
    canonical = str(UUID(value or ""))
    _require(canonical == value.lower())
    return canonical


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _text(value):
    _require(value.strip() and not _PRIVATE.search(value) and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value))
    return value.strip()


@dataclass
class Comment:
    text: str
    author: str
    view: str = ""
    guid: str = field(default_factory=lambda: str(uuid4()))
    date: str = field(default_factory=_now)
    modified: str = ""
    editor: str = ""


@dataclass
class Topic:
    title: str
    author: str
    guid: str = field(default_factory=lambda: str(uuid4()))
    date: str = field(default_factory=_now)
    kind: str = "Issue"
    status: str = "Open"
    details: dict = field(default_factory=dict)
    comments: list[Comment] = field(default_factory=list)
    viewpoints: list[bcf_view.Viewpoint] = field(default_factory=list)
    warnings: set[str] = field(default_factory=set)

    def reply(self, text, author, view=""):
        self.comments.append(Comment(_text(text), _text(author), view))

    @property
    def notices(self):
        return self.warnings.union(*(view.warnings for view in self.viewpoints))


def create(title, author, scene, saved, image):
    topic = Topic(_text(title), _text(author))
    topic.viewpoints.append(bcf_view.capture(scene, saved, image))
    return topic


def _image(raw):
    """Only pixel data crosses the boundary, including for previously imported images."""
    with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG")) as img:
        _require(img.width * img.height <= 16_000_000 and not getattr(img, "is_animated", False))
        pixels = img.convert("RGBA")
        pixels.info.clear()
        out = io.BytesIO()
        pixels.save(out, format="PNG")
        _require(out.tell() <= _MEMBER)
        return out.getvalue()


MAX_XML_DEPTH = 64
MAX_XML_NODES = 200_000


class _Tree(ET.TreeBuilder):
    depth = nodes = 0

    def start(self, tag, attrs):
        self.depth += 1
        self.nodes += 1
        _require(self.depth <= MAX_XML_DEPTH and self.nodes <= MAX_XML_NODES)
        return super().start(tag, attrs)

    def end(self, tag):
        self.depth -= 1
        return super().end(tag)


def _xml(raw, tag):
    text = raw.decode("utf-8-sig")
    _require("<!DOCTYPE" not in text and "\0" not in text)
    node = ET.fromstring(text, parser=ET.XMLParser(target=_Tree()))
    _require(node.tag == tag)
    return node


def _one(parent, tag, default=None):
    nodes = parent.findall(tag)
    if not nodes and default is not None:
        return default
    _require(len(nodes) == 1 and not len(nodes[0]))
    return nodes[0].text or ""


def _date(value):
    _require("T" in value)
    datetime.fromisoformat(value)
    return value


def _topic(markup, folder, read, image):
    records = markup.findall("Topic")
    _require(len(records) == 1)
    node = records[0]
    topic = Topic(_one(node, "Title"), _one(node, "CreationAuthor"), _id(node.get("Guid")),
                  _date(_one(node, "CreationDate")), node.get("TopicType", ""), node.get("TopicStatus", ""))
    _require(topic.guid == folder.lower() and topic.title.strip() and topic.author.strip())
    for item in node:
        key = item.tag
        if key not in _FIELDS:
            topic.warnings.add("extras")
        elif key not in ("Title", "CreationDate", "CreationAuthor"):
            value = item.text or ""
            if key.endswith("Date"):
                _date(value)
            if key == "Index":
                _require(-2**31 <= int(value) < 2**31)
            _require(key == "Labels" or key not in topic.details)
            topic.details.setdefault(key, []).append(value)
    ids = set()
    for entry in markup.findall("Viewpoints"):
        view = bcf_view.Viewpoint(_id(entry.get("Guid")))
        _require(view.guid not in ids)
        ids.add(view.guid)
        _require(entry.find("Viewpoint") is not None or entry.find("Snapshot") is not None)
        for tag in ("Viewpoint", "Snapshot"):
            name = _one(entry, tag, "")
            if not name:
                continue
            _require(not re.search(r"[/\\:]", name) and name not in (".", ".."))
            raw = read(folder + "/" + name)
            if tag == "Snapshot":
                view.snapshot = image(raw)
            else:
                root = _xml(raw, "VisualizationInfo")
                _id(root.get("Guid"))
                bcf_view.parse(view, root)
        topic.viewpoints.append(view)
    comments = set()
    for entry in markup.findall("Comment"):
        ref = entry.find("Viewpoint")
        link = _id(ref.get("Guid")) if ref is not None else ""
        comment = Comment(_one(entry, "Comment"), _one(entry, "Author"), link, _id(entry.get("Guid")),
                          _date(_one(entry, "Date")), _one(entry, "ModifiedDate", ""), _one(entry, "ModifiedAuthor", ""))
        _require(comment.guid not in comments and comment.author.strip() and (not link or link in ids))
        if comment.modified:
            _date(comment.modified)
        comments.add(comment.guid)
        topic.comments.append(comment)
    return topic


def _load(archive):
    members = {}
    total = 0
    for info in archive.infolist():
        name = info.orig_filename.replace("\\", "/").removesuffix("/")
        _require(not re.search(r"[:\x00]", name) and all(x not in ("", ".", "..") for x in name.split("/")))
        _require(name.casefold() not in members and info.file_size <= _MEMBER and not info.flag_bits & 1)
        _require(info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED))
        total += info.file_size
        members[name.casefold()] = info
    _require(total <= _LIMIT and len(members) <= containers.MAX_MEMBERS)
    used = set()

    def read(name):
        key = name.casefold()
        _require(key in members and key not in used)
        used.add(key)
        return archive.read(members[key])

    version = _xml(read("bcf.version"), "Version")
    _require(version.get("VersionId") == "2.1")
    topics = []
    size = 0

    def image(raw):
        nonlocal size
        result = _image(raw)
        size += len(result)
        _require(size <= _LIMIT)
        return result

    for name in members:
        if name == "markup.bcf" or name.endswith("/markup.bcf"):
            _require(name.count("/") == 1)
            topic = _topic(_xml(read(name), "Markup"), name.split("/")[0], read, image)
            topics.append(topic)
    _require(topics and len({t.guid for t in topics}) == len(topics))
    return topics


def load(path, *, context=None):
    try:
        with Path(path).open("rb") as stream:
            _require(stream.seek(0, 2) <= _LIMIT)
            stream.seek(0)
            with containers.checked_zip(stream) as archive:
                return _load(archive)
    except (zipfile.BadZipFile, OSError, ET.ParseError, zlib.error, Image.DecompressionBombError,
            SyntaxError, EOFError, NotImplementedError, OverflowError) as error:
        raise ValueError("Invalid BCF archive") from error


def _serialize(node):
    for element in node.iter():
        for value in [element.text, *element.attrib.values()]:
            if value and value.strip():
                _text(value)
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def _members(topic):
    markup = ET.Element("Markup")
    node = ET.SubElement(markup, "Topic", Guid=_id(topic.guid))
    if topic.kind:
        node.set("TopicType", topic.kind)
    if topic.status:
        node.set("TopicStatus", topic.status)
    fields = dict(topic.details, Title=[_text(topic.title)], CreationDate=[_date(topic.date)],
                  CreationAuthor=[_text(topic.author)])
    for name in _FIELDS:
        for value in fields.get(name, []):
            ET.SubElement(node, name).text = value
    for c in topic.comments:
        entry = ET.SubElement(markup, "Comment", Guid=_id(c.guid))
        ET.SubElement(entry, "Date").text = _date(c.date)
        ET.SubElement(entry, "Author").text = _text(c.author)
        ET.SubElement(entry, "Comment").text = c.text
        if c.view:
            _require(any(v.guid == c.view for v in topic.viewpoints))
            ET.SubElement(entry, "Viewpoint", Guid=c.view)
        if c.modified:
            ET.SubElement(entry, "ModifiedDate").text = _date(c.modified)
        if c.editor:
            ET.SubElement(entry, "ModifiedAuthor").text = c.editor
    first_image = True
    for i, view in enumerate(topic.viewpoints):
        entry = ET.SubElement(markup, "Viewpoints", Guid=_id(view.guid))
        name = f"{view.guid}.bcfv" if i else "viewpoint.bcfv"
        ET.SubElement(entry, "Viewpoint").text = name
        yield name, _serialize(bcf_view.serialize(view))
        if view.snapshot:
            name = "snapshot.png" if first_image else f"{view.guid}.png"
            first_image = False
            ET.SubElement(entry, "Snapshot").text = name
            yield name, _image(view.snapshot)
        ET.SubElement(entry, "Index").text = str(i)
    yield "markup.bcf", _serialize(markup)


def pack(topics, *, context=None):
    """Build before publishing. Cancellation cannot leave a partial destination."""
    _require(topics and len({topic.guid for topic in topics}) == len(topics))
    buffer = io.BytesIO()
    version = ET.Element("Version", VersionId="2.1")
    ET.SubElement(version, "DetailedVersion").text = "2.1"
    size = 0
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("bcf.version", _serialize(version))
        for topic in topics:
            for name, contents in _members(topic):
                size += len(contents)
                _require(size < _LIMIT - 1024 and len(contents) <= _MEMBER and len(archive.filelist) < containers.MAX_MEMBERS)
                archive.writestr(f"{topic.guid}/{name}", contents)
    _require(buffer.tell() <= _LIMIT)
    return buffer.getvalue()
