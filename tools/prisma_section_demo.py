"""Open Prisma's synthetic section scene in the common 3D viewport."""
from pathlib import Path
import os
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / 'tests' / 'data' / 'ifc' / 'r575-sintetico.ifc'
BASEMENT = """
#151=IFCCARTESIANPOINT((0.0,10.0,-2.9));
#152=IFCAXIS2PLACEMENT3D(#151,$,$);
#153=IFCLOCALPLACEMENT(#17,#152);
#154=IFCSLAB('0000000000000000000031',$,'BASEMENT',$,$,#153,#108,$,.FLOOR.);
"""


def fixture(cache):
    from meridiana.app import jobs
    from meridiana.app.exchange import ifc_import, ifc_worker
    from meridiana.app.session import ProjectSession
    from meridiana.core.model import model

    project = model.Project(name='Prisma')
    cache.mkdir()
    sample = cache / 'section.ifc'
    text = SAMPLE.read_text(encoding='utf-8')
    text = text.replace('#122,#135),#18);', '#122,#135,#154),#18);')
    sample.write_text(text.replace('ENDSEC;\nEND-ISO', BASEMENT + 'ENDSEC;\nEND-ISO'), encoding='utf-8')
    found = ifc_worker.read(str(sample), 'direct', lambda fraction, word: None, None, str(cache))
    ifc_import.apply(project, ifc_import.plan(found, project, 'origin', None, name='IFC', source_name=sample.name))
    building = model.Building(id='demo-building', name='Capannone',
                              footprint=[[14, 0], [32, 0], [32, 12], [14, 12]], height=4)
    project.buildings.append(building)
    field = model.SubField(id='demo-field', name='Moduli', building=building.id, filled=True,
                           ring=[[14.5, 0.5], [31.5, 0.5], [31.5, 11.5], [14.5, 11.5]], params={'tilt': 15.0})
    project.subfields.append(field)
    session = ProjectSession(project)
    results, keys, _ = jobs.layout_of(project, {})
    session.layout_done(session.generation, results, keys)
    return session


def main():
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtQuickControls2 import QQuickStyle
    from PySide6.QtWidgets import QApplication
    from meridiana import i18n
    from meridiana.gui.backend.scene_host import SceneWindow

    QQuickStyle.setStyle('Basic')
    app = QApplication([sys.argv[0]])
    i18n.setup('it')
    with tempfile.TemporaryDirectory(prefix='prisma-section-') as directory:
        cache = Path(directory)
        host = SceneWindow(fixture(cache / 'ifc'), cache / 'scene', title='Prisma · Sezione 3D')
        host.window.show()
        code = app.exec()
        host.close()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        return code


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'src'))
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')
    sys.exit(main())
