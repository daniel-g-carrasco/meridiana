"""What leaves the PC when Meridio asks a cloud model (study 14, 6.6; task 14, step 3), decided here and nowhere
else:
- the local model is the default, and a cloud provider is asked only after the designer's consent, given once per
  provider and kept in the settings (`consented`, `consent`); the card says what would leave (`what_leaves`);
- a project marked reserved never goes to the cloud, whatever the settings (`allowed`): its questions go to the
  local model;
- towards the cloud the project's and the whole archive's names, paths and job codes are replaced by placeholders,
  and put back in what the model writes (`Redactor`); reserved rows are filtered before the project tools answer,
  and questions about reserved material stay local; the coordinates are rounded to 0.01 degree (about 1 km) by the
  tools themselves, for every model: none needs them closer;
- images (R320) leave only when attached, after a consent each time, and are not redacted: the card says that a
  screenshot can show the address and the names (`picture_warning`);
- from the cloud back to the local model, yes (it is more private); from the local model to the cloud, never by
  itself;
- the «local» server is local only on a loopback address (`is_local`, S1): one typed by hand that names another
  computer is treated as the cloud is, consent under its address (`server_id`), redaction, never a reserved project.
No Qt."""

from __future__ import annotations

import copy
import datetime as dt
import ipaddress
import re
import socket
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from meridiana.i18n import _

PLACEHOLDERS = {"project": "[PROJECT]", "address": "[ADDRESS]", "file": "[FILE]"}
# What a cloud model is told of them (context.system, cloud only): a local model never sees a placeholder, and the
# sentence taught a small one to coin its own («[PHASE]», study 50, 3.7)
INSTRUCTION = ("Text in square brackets such as [PROJECT], [ADDRESS] or [FILE] stands for a name withheld for "
               "privacy: write it as it is.")
PART = 4                        # a part of the address shorter than this («MI», «20») is not a secret by itself


def provider_names() -> dict:
    return {"anthropic": "Anthropic (Claude)"}


@dataclass
class Redactor:
    """The secrets of a project and their placeholders, longest first so that a name inside another is not cut."""
    pairs: list = field(default_factory=list)          # (secret, placeholder)

    @classmethod
    def of(cls, project, path: Path | str | None = None, more: dict | None = None) -> Redactor:
        """The project's name, its address (and the parts of it between commas), the file's name; `more` adds
        others by kind (a client's name, when the report has one)."""
        found: list[tuple[str, str]] = []

        def add(secret, placeholder: str) -> None:
            secret = (secret or "").strip()
            if len(secret) >= PART and all(secret.casefold() != s.casefold() for s, _p in found):
                found.append((secret, placeholder))
        add(project.name, PLACEHOLDERS["project"])
        address = project.site.address or ""
        add(address, PLACEHOLDERS["address"])
        for part in re.split(r"[,;\n]", address):
            add(part, PLACEHOLDERS["address"])
        if path:
            add(str(Path(path)), PLACEHOLDERS["file"])
            add(Path(path).stem, PLACEHOLDERS["file"])
            add(Path(path).name, PLACEHOLDERS["file"])
        for kind, secret in (more or {}).items():
            add(secret, f"[{kind.upper()}]")
        found.sort(key=lambda pair: -len(pair[0]))
        return cls(found)

    def with_archive(self, rows: list[dict]) -> Redactor:
        """Add every project identifier, including reserved and short names, before anything goes to the cloud."""
        found = list(self.pairs)
        for row in rows:
            values = [row.get(key, "") for key in
                      ("path", "name", "title", "address", "job_code", "job_name", "client_name", "text")]
            path = Path(row.get("path", ""))
            values.extend([path.stem, path.name])
            for value in values:
                secret = str(value or "").strip()
                if secret and all(secret.casefold() != known.casefold() for known, _p in found):
                    found.append((secret, f"[ARCHIVE_{len(found) + 1}]"))
        found.sort(key=lambda pair: -len(pair[0]))
        self.pairs = found
        return self

    def redact(self, text: str) -> str:
        for secret, placeholder in self.pairs:
            text = re.sub(re.escape(secret), placeholder, text, flags=re.IGNORECASE)
        return text

    def restore(self, text: str) -> str:
        """What the model wrote with the placeholders, with the real names again (the first secret of each
        placeholder: the whole name, not a part of it)."""
        first: dict = {}
        for secret, placeholder in sorted(self.pairs, key=lambda pair: -len(pair[0])):
            first.setdefault(placeholder, secret)
        for placeholder, secret in first.items():
            text = text.replace(placeholder, secret)
        return text

    def messages(self, messages: list[dict]) -> list[dict]:
        """A copy of the conversation as it may leave: the questions and the tools' answers redacted. An answer of
        the cloud model itself (`raw`) came from there and goes back as it is."""
        out = copy.deepcopy(messages)
        for m in out:
            if m["role"] in ("user", "tool") or (m["role"] == "assistant" and not m.get("raw")):
                m["content"] = self.redact(m.get("content") or "")
            for c in m.get("calls") or []:
                c["arguments"] = _redact_value(c.get("arguments"), self)
        return out


def _redact_value(value, redactor: Redactor):
    if isinstance(value, str):
        return redactor.redact(value)
    if isinstance(value, dict):
        return {k: _redact_value(v, redactor) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact_value(v, redactor) for v in value]
    return value


def consented(consents: dict, family: str) -> bool:
    """Whether the designer said yes to this provider (the settings' table: provider -> [date])."""
    return bool(consents.get(family))


def consent(consents: dict, family: str, today: dt.date | None = None) -> dict:
    """The table with the consent to `family` given today."""
    return {**consents, family: [(today or dt.date.today()).isoformat()]}


def requires_local(question: str) -> bool:
    """A question about reserved material is not even redacted for the cloud: it stays on this PC."""
    return re.search(r"riservat|reserved|confidential", question.casefold()) is not None


def is_local(url: str) -> bool:
    """Whether a server's address is this PC (S1): a loopback address (127.0.0.0/8, ::1) or «localhost» when the
    system resolves it only to loopback. Any other one, a name or an address of the network, leaves the PC."""
    try:
        host = urlsplit((url or "").strip()).hostname
    except ValueError:
        return False
    if not host:
        return False
    try:
        return _loopback(host)
    except ValueError:
        pass
    if host.rstrip(".") != "localhost":
        return False
    try:
        found = socket.getaddrinfo(host, None)
    except OSError:
        return False
    try:
        return bool(found) and all(_loopback(str(info[4][0]).split("%")[0]) for info in found)
    except ValueError:
        return False


def _loopback(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    return (getattr(ip, "ipv4_mapped", None) or ip).is_loopback


def server_id(url: str) -> str:
    """The key of the consent to a local server that is not on this PC: its address."""
    return "local:" + (url or "").strip().rstrip("/")


def allowed(project, family: str, consents: dict) -> str:
    """Whether a question may go to a cloud provider now: "" yes, "reserved" (never, for this project) or
    "consent" (to be asked first)."""
    if getattr(project, "reserved", False):
        return "reserved"
    if not consented(consents, family):
        return "consent"
    return ""


def what_leaves(family: str, model: str) -> list[str]:
    """The lines of the consent card: what is sent, to whom, what they do with it (study 14, 3.1 and 6.6)."""
    who = provider_names().get(family, family)
    return [
        _("{who}, model {model}, receives the conversation and data Meridio reads to answer, such as summaries, "
          "checks and results. Meridio sends this content without uploading the project file.").format(
              who=who, model=model),
        _("Meridio replaces recognized identifiers, such as project names, addresses, paths and job codes, with "
          "aliases. Site coordinates in the project summary are rounded to about 1 km."),
        _("Anthropic does not train its models on what the API receives and deletes it within 30 days (its "
          "commercial terms, read on 22/10/2026). The servers may be outside the EU."),
        _("Meridio uses the local model for reserved projects. MCP clients can read project summaries, including "
          "building names and the site address, if the project is on the access list and the MCP privacy settings "
          "allow it. The client can forward the data to external services, including cloud services."),
        _("Images leave only when you attach them, after asking you each time: aliases cannot reach inside a "
          "picture."),
    ]


def picture_warning() -> str:
    """What the consent card says when images would leave (R320): a picture is not redacted."""
    return _("A screenshot can show the site's address, the project's and the client's names, a map: the aliases "
             "do not reach inside a picture. Remove what should not leave, or use the local model.")
