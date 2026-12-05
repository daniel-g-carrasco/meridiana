"""The words of the Report page, in the language in use (a part of report.py: its `labels`)."""
from __future__ import annotations

from meridiana.i18n import _

WORDS = {
    "title": "Technical report", "section": "Report", "template": "Template", "profile": "Signed by",
    "clientHint": "as the cover will say it", "revisionHint": "for example Rev. 0",
    "profiles": "Profiles…", "client": "Client", "revision": "Revision", "address": "The site's address",
    "register": "Export the register of the calculations too", "chapters": "Chapters",
    "sunMap": "Include the sun map",
    "attachments": "Attachments", "add": "Add PDF files…", "remove": "Remove", "up": "Move up", "down": "Move down",
    "preview": "Preview", "export": "Technical report (PDF, ODT, DOCX)", "cancel": "Cancel",
    "contents": "Contents", "closeContents": "Close contents",
    "contentsEmpty": "The contents appear with the preview", "goToPage": "Go to page",
    "compute": "Compute", "pageOf": "Page {n} of {total}", "zoomIn": "Zoom in", "zoomOut": "Zoom out",
    "pdfFilter": "PDF (*.pdf)", "odtFilter": "OpenDocument text, editable (*.odt)",
    "docxFilter": "Word document, editable (*.docx)", "exportAnyway": "Export with these numbers",
    "staleTitle": "Numbers not up to date", "computeExport": "Compute and then export", "exportCancel": "Cancel",
    "staleBody": "The project changed after this computation: the report would carry the numbers of before.",
    "empty": "Compute the production to see the report: its chapters are made of the results.",
    "emptyTitle": "No report yet", "computing": "Computing the production…",
    "attachmentNote": "PDF files after the last chapter, each behind a page that names it: the datasheets "
                      "of the modules and of the inverters, the certificates.",
}


def labels() -> dict:
    return {key: _(text) for key, text in WORDS.items()}
