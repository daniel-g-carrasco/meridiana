"""Private review forms and product evidence must correspond to the same catalogue revision."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

import _setup
from meridiana.data import catalog

spec = importlib.util.spec_from_file_location("catalog_review", _setup.ROOT / "tools/catalog_review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class Review(unittest.TestCase):
    def test_partial_and_stale_reviews_cannot_approve_a_batch(self):
        added = dict(manufacturer="Test", model="B", markets=["DE"], ac_power_nominal_w=6000)
        rows = list(review.changes("inverters", [], [added]))
        batch = dict(rows=rows, author="Author", files={"inverters": "old"})
        sheet = review.form(batch)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            doc = root / "data.pdf"
            doc.write_bytes(b"synthetic fixture")
            decision = sheet["decisions"][0]
            decision.update(comment="Nominal AC checked", evidence=[
                dict(file=doc.name, sha256=hashlib.sha256(doc.read_bytes()).hexdigest(), page="2")])
            sheet["reviewer"] = "Second"
            with self.assertRaises(ValueError):
                review.verify(batch, sheet, root)
            decision["status"] = "approved"
            review.verify(batch, sheet, root)
            for changed in [dict(sheet, decisions=[]), dict(sheet, reviewer=" author "),
                            dict(sheet, batch=dict(batch, files={"inverters": "new"}))]:
                with self.assertRaises(ValueError):
                    review.verify(batch, changed, root)
            other = copy.deepcopy(sheet)
            other["decisions"][0]["evidence"][0]["page"] = ""
            with self.assertRaises(ValueError):
                review.verify(batch, other, root)
            with doc.open("ab") as stream:
                stream.write(b" changed")
            with self.assertRaises(ValueError):
                review.verify(batch, sheet, root)

    def test_add_update_remove_and_ambiguous_names(self):
        a = dict(manufacturer="Test", model="A")
        b = dict(a, model="B")
        removed, edited = list(review.changes("inverters", [a, b], [dict(b, markets=["ES"])]))
        self.assertEqual((removed["change"], edited["fields"]), ("removed", ["markets"]))
        with self.assertRaises(ValueError):
            list(review.changes("inverters", [], [a, a]))

    def test_market_filter_is_consistent_across_country_and_global_editions(self):
        for value in ("DE", "Global", "global", "EMEA", "PT", "EU", "IT", "CH", "GB", "NL", "BE", "FR", "PL", "AT", "ES"):
            self.assertTrue(catalog.in_market(dict(markets=[value]), catalog.EUROPE), value)
        for markets in ([], ["US"], ["AU"]):
            self.assertFalse(catalog.in_market(dict(source="cec", markets=markets), catalog.EUROPE))
        self.assertTrue(catalog.in_market(dict(source="personal"), catalog.EUROPE))
        self.assertFalse(catalog.in_market(dict(markets=["DE"]), "IT"))
