"""File's browsing catalogue never chooses a product for the project."""
from PySide6.QtCore import Slot
from .catalog import CatalogBackend


class BrowseCatalog(CatalogBackend):
    choosing = False

    @Slot()
    def choose(self):
        if self.choosing:
            super().choose()

    @Slot(str)
    def readProduct(self, url):
        if self.editorBusy:
            return
        self.beginEdit(False)
        self.importPvsystInto(url)
