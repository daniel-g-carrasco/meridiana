"""R731 (12): the report's PDF attachments read below the window (app/report/attachment_read.py), as the job of the
center reads them: the pages of a file, why one is left out, in the project's order."""
import tempfile
import unittest
from pathlib import Path

import _setup  # noqa: F401  (src on the path)
from meridiana.app.report import attachment_read
from meridiana.app.session import ProjectSession
from meridiana.core.model import model


class AttachmentRead(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

    def pdf(self, name, pages):
        from pypdf import PdfWriter
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=200, height=200)
        path = Path(self.temp.name) / name
        writer.write(path)
        return str(path)

    def test_the_job_reads_the_pages_and_says_why_a_file_is_left_out(self):
        good, broken = self.pdf('scheda.pdf', 3), Path(self.temp.name) / 'rotto.pdf'
        broken.write_text('not a pdf', encoding='utf-8')
        project = model.Project()
        project.report = dict(project.report or {}, attachments=[{'path': good, 'title': 'Scheda'}, {'path': str(broken)},
                                                                   {'path': str(Path(self.temp.name) / 'manca.pdf')}])
        rows = attachment_read.run(attachment_read.request(ProjectSession(project).photo()), None)
        self.assertEqual([r['path'] for r in rows], [good, str(broken), str(Path(self.temp.name) / 'manca.pdf')])
        self.assertEqual((rows[0]['pages'], rows[0]['problem'], rows[0]['title']), (3, '', 'Scheda'))
        self.assertEqual(rows[1]['pages'], 0)
        self.assertTrue(rows[1]['problem'])
        self.assertTrue(rows[2]['problem'])


if __name__ == '__main__':
    unittest.main()
