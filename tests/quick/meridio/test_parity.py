"""One synthetic provider: the conversation of the Quick, as the Widgets had it (R389)."""
import unittest
from copy import deepcopy

from PySide6.QtCore import QObject, QPoint, QPointF, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from meridiana.gui.quick_lifetime import delete_qt_owner

from _setup import wait_until
from meridiana.app.platform.config import Config
from meridiana.gui.backend.assistant import build_page
from meridiana.gui.backend.assistant_chat import AssistantChat
from quick.meridio.support import Host, KeyStore, Provider, Voice


class ParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(['meridio-parity'])

    def dispose(self, window, engine):
        window.close()
        delete_qt_owner(engine)

    def quick(self):
        cfg = Config(assistant_introduced=True, assistant_local_model='test-model')
        chat = AssistantChat(Host(), cfg, voice=Voice(), key_store=KeyStore())
        fake = Provider(text='**Risultato**\n\nN_max = floor(V_max / Voc_cold)\n\n- Una verifica per ogni stringa.')
        chat.make_local = lambda: fake
        self.addCleanup(chat.close)
        return chat, fake

    def test_identical_prompt_tools_messages_bill_and_answers(self):
        # the prompt, the tools, the messages, the bill and the answers the Widgets gave for the same question
        # (recorded on 10/11/2026, quick/aiuti/riferimenti.py)
        from quick.aiuti import riferimenti
        quick, fake = self.quick()
        quick.ask('Spiegami le verifiche delle stringhe.')
        self.assertTrue(wait_until(self.app, lambda: not quick.busy, 5))
        # Check both localized search instructions verbatim before comparing the rest with the Italian-only record.
        request = deepcopy(fake.requests[0][:3])
        manual = next(tool for tool in request[2] if tool['name'] == 'search_manual')
        query = manual['parameters']['properties']['query']
        self.assertIn('(in the interface language)', manual['description'])
        self.assertEqual(query['description'], 'a few words in the current interface language')
        manual['description'] = manual['description'].replace('(in the interface language)', '(in Italian)', 1)
        query['description'] = 'a few words, in Italian'
        riferimenti.check(self, {'request': request, 'messages': quick.conversation.messages,
                                 'bill': quick.conversation.bill, 'view': quick.view.messages})

    def test_real_qml_field_enter_stream_cards_and_provider_menu(self):
        chat, fake = self.quick()
        engine, window, theme = build_page(chat=chat)
        self.assertTrue(QTest.qWaitForWindowExposed(window))
        QTest.qWait(250)
        def cleanup():
            errors = list(engine._assistant_diagnostics)
            self.dispose(window, engine)
            self.assertEqual(errors, [])
        self.addCleanup(cleanup)
        root = window.findChild(QObject, 'assistantLayer')
        question = root.findChild(QObject, 'assistantQuestion')
        question.forceActiveFocus()
        # QWindow receives keyClick, never the real desktop keyboard.
        for char in 'test':
            QTest.keyClick(window, char)
        QTest.keyClick(window, Qt.Key.Key_Return)
        self.assertTrue(wait_until(self.app, lambda: bool(fake.requests) and not chat.busy, 5))
        QTest.qWait(80)
        self.assertIn('Risultato', chat.messages[-1]['bodyHtml'])
        self.assertFalse(window.grabWindow().isNull())
        chat.show_setup()
        QTest.qWait(100)
        card = chat.cards[0]
        chat.cardAction(card['id'], 'configure')
        QTest.qWait(100)
        self.assertEqual(root.property('page'), 'setup')
        self.assertEqual(engine._assistant_diagnostics, [])

    def test_help_button_and_f1_use_the_same_backend(self):
        engine, window, _ = build_page()
        self.addCleanup(self.dispose, window, engine)
        self.assertTrue(QTest.qWaitForWindowExposed(window))
        QTest.qWait(220)
        mark = window.findChild(QObject, 'assistantHelpButton')        # the «?» of the card (R469: 16 px)
        centre = mark.mapToScene(QPointF(mark.width() / 2, mark.height() / 2))
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(centre.x()), round(centre.y())))
        QTest.qWait(380)
        root = window.findChild(QObject, 'assistantLayer')
        self.assertEqual(root.property('page'), 'help')
        self.assertEqual(engine._assistant_help.content['id'], 'phase.production')
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.keyClick(window, Qt.Key.Key_F1)
        self.assertEqual(engine._assistant_help.content['id'], 'phase.production')
        root.forceActiveFocus()
        QTest.keyClick(window, Qt.Key.Key_F1)
        self.assertEqual(engine._assistant_help.content['id'], 'phase.model')
