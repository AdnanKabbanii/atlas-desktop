import tempfile
from main import *
from PyQt6.QtWidgets import QTabWidget, QPushButton
from PyQt6 import sip

app = QApplication(["atlas-test"])
app.setOrganizationName("AtlasTest")
app.setApplicationName("OfflineTest")
with tempfile.TemporaryDirectory() as folder:
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, folder)
    profile = QWebEngineProfile()
    w = Atlas(profile, True)
    w.show()
    app.processEvents()
    w.dusk.finish()
    w.toggle_privacy()
    assert w.stack.currentIndex() == 1
    w.show_whatsapp()
    w.zoom_in()
    assert w.zoom == 110
    d = Settings(w)
    style_settings(d)
    d.show()
    app.processEvents()
    tabs = d.findChild(QTabWidget)
    assert tabs.count() == 3
    for i in range(3):
        tabs.setCurrentIndex(i)
        app.processEvents()
    d.findChild(QPushButton).click()
    app.processEvents()
    w.close()
    sip.delete(w)
    sip.delete(profile)
    print("Offline checks passed")
