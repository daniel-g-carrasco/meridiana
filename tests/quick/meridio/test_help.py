"""R383: one authoritative help catalogue, manual and resumable tour."""
import unittest
from unittest.mock import patch

from meridiana.app.interface import help as helps, tour
from meridiana.app.platform.config import Config
from meridiana.gui.backend.assistant_help import AssistantHelp


def manual_with_duplicate_headings():
    # Keep both headings more than a viewport apart, with room to scroll past the second.
    padding = "A paragraph of instructions that wraps in the assistant's narrow column.\n\n" * 36
    return ("# Start\n\nSee [Inputs](#inputs) and [Inputs](#inputs-1).\n\n"
            f"{padding}## Inputs\n\nFirst\n\n{padding}## Inputs\n\nSecond\n\n{padding}")


class HelpTest(unittest.TestCase):
    def test_manual_links_target_the_heading_even_when_the_title_is_mentioned_earlier(self):
        from PySide6.QtGui import QTextDocument

        service = AssistantHelp()
        sample = manual_with_duplicate_headings()
        with patch.object(helps, 'manual_text', return_value=sample):
            self.assertTrue(service.openManual("README.md"))
        doc = QTextDocument()
        doc.setMarkdown(sample)
        for anchor, expected in (("inputs", "First"), ("inputs-1", "Second")):
            block = doc.findBlock(service.anchorPosition(anchor))
            self.assertEqual(block.blockFormat().headingLevel(), 2)
            self.assertEqual(block.next().text(), expected)
        self.assertEqual(service.anchorPosition("missing"), 0)

    def test_manual_scrolls_to_duplicate_headings_on_first_open_and_following_links(self):
        from meridiana.gui.backend.assistant import build_page
        from meridiana.gui.quick_lifetime import delete_qt_owner
        from quick.gestures import item, wait_for_layout

        engine, window, _ = build_page('meridio', options={'reducedMotion': True}, height=720)
        self.addCleanup(delete_qt_owner, engine)
        self.addCleanup(window.close)
        service = engine._assistant_help
        self.assertIsNone(item(window, 'manualBody', required=False))
        with patch.object(helps, 'manual_text', return_value=manual_with_duplicate_headings()):
            # The first signal creates the page through AssistantLayer's loader.
            self.assertTrue(service.openManual('README.md#inputs-1'))
            wait_for_layout(window)
            scroll = item(window, 'manualScroll')
            body = item(window, 'manualBody')
            view = scroll.property('contentItem')
            text = body.getText(0, body.property('length')).replace('\u2029', '\n')

            def check_heading(marker):
                # Locate the heading independently of the service in the rendered text.
                pos = text.index('Inputs\n' + marker)
                rect = body.positionToRectangle(pos)
                self.assertGreater(view.property('contentY'), 0)
                self.assertAlmostEqual(body.mapToItem(view, 0, rect.y()).y(), scroll.property('air'), delta=1)

            check_heading('Second')
            self.assertTrue(service.followLink('#inputs'))
            wait_for_layout(window)
            check_heading('First')
            self.assertTrue(service.openManual('README.md'))
            wait_for_layout(window)
            self.assertEqual(view.property('contentY'), 0)

    def test_every_help_keeps_the_widgets_content_and_links(self):
        service = AssistantHelp()
        for key, value in helps.texts().items():
            self.assertTrue(service.request(key))
            self.assertEqual(service.content['title'], value.title)
            self.assertEqual(service.content['text'], value.text)
            self.assertEqual(service.content['sources'], helps.sources(value))
            self.assertEqual(service.content['manual'], value.manual)
            self.assertEqual(service.content['pedigree'], value.pedigree)
        previous = service.content
        self.assertFalse(service.request('missing'))
        self.assertEqual(service.content, previous)

    def test_manual_is_internal_and_cannot_escape_its_catalogue(self):
        service = AssistantHelp()
        for chapter in helps.CHAPTERS:
            self.assertTrue(service.openManual(chapter))
            self.assertTrue(service.manualText)
        before = service.manualText
        self.assertFalse(service.openManual('../../README.md'))
        self.assertFalse(service.openManual('https://example.com'))
        self.assertEqual(service.manualText, before)

    def test_ask_and_how_emit_the_core_question_and_target(self):
        service = AssistantHelp()
        questions, targets = [], []
        service.askRequested.connect(questions.append)
        service.howRequested.connect(targets.append)
        service.request('phase.production')
        service.ask()
        service.how()
        self.assertEqual(questions, [helps.question(helps.get('phase.production'))])
        self.assertEqual(targets, ['production'])

    def test_tour_uses_all_core_steps_and_saves_resume(self):
        cfg = Config()
        saved, targets = [], []
        service = AssistantHelp(cfg=cfg, save=lambda: saved.append(cfg.tour_step))
        service.navigateRequested.connect(targets.append)
        service.startTour(False)
        for index, step in enumerate(tour.steps()):
            self.assertEqual(service.tourStep['id'], step.id)
            self.assertEqual(service.tourStep['points'], list(step.points))
            self.assertEqual(targets[-1], list(step.target))
            if index < len(tour.steps()) - 1:
                service.next()
        service.previous()
        service.pauseTour()
        self.assertEqual(cfg.tour_status, 'paused')
        service.startTour(True)
        self.assertEqual(service.tourIndex, len(tour.steps()) - 2)
        service.next()
        service.next()
        self.assertEqual(cfg.tour_status, 'done')
        self.assertTrue(saved)
