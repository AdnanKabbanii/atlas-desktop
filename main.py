"""Atlas Desktop, an independent client for WhatsApp Web."""

import sys
import re
from pathlib import Path
from PyQt6.QtCore import Qt, QUrl, QSettings, QStandardPaths, QLockFile
from PyQt6.QtGui import QIcon, QFontDatabase
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
    QLabel,
    QMessageBox,
)
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PyQt6.QtWebEngineWidgets import QWebEngineView
from sidebar import Sidebar
from settings import Settings
from atlas_nebula import apply_nebula, style_settings

ASSETS = Path(__file__).resolve().parent
VERSION = "0.8.1-beta.1"


class ChatPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, main_frame):
        if not main_frame:
            return True
        if (
            url.scheme() == "https"
            and url.host() == "web.whatsapp.com"
            and url.port(443) == 443
        ):
            return True
        return url.toString() == "about:blank"


class Atlas(QMainWindow):
    def __init__(self, profile, offline=False):
        super().__init__()
        self.setWindowTitle("Atlas — Unofficial WhatsApp client")
        self.resize(1280, 800)
        self.setMinimumSize(800, 500)
        self.prefs = QSettings()
        self.zoom = self.prefs.value("zoom", 100, type=int)
        self.always_on_top = self.prefs.value("always_on_top", False, type=bool)
        self.profile = profile
        self.browser = QWebEngineView(self)
        self.page = ChatPage(profile, self.browser)
        self.browser.setPage(self.page)
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.stack = QStackedWidget()
        self.stack.addWidget(self.browser)
        self.stack.addWidget(QLabel())
        self.stack.setCurrentIndex(int(self.prefs.value("privacy", False, type=bool)))
        self.sidebar = Sidebar(self)
        layout.addWidget(self.sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(container)
        self.browser.setZoomFactor(self.zoom / 100)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.always_on_top)
        apply_nebula(self)
        self.browser.setUrl(
            QUrl("about:blank" if offline else "https://web.whatsapp.com/")
        )

    def show_whatsapp(self):
        self.stack.setCurrentIndex(0)

    def toggle_privacy(self):
        self.stack.setCurrentIndex(1 - self.stack.currentIndex())

    def set_zoom(self, value):
        self.zoom = max(50, min(200, value))
        self.browser.setZoomFactor(self.zoom / 100)
        self.prefs.setValue("zoom", self.zoom)

    def zoom_in(self):
        self.set_zoom(self.zoom + 10)

    def zoom_out(self):
        self.set_zoom(self.zoom - 10)

    def set_always_on_top(self, enabled):
        self.always_on_top = enabled
        self.prefs.setValue("always_on_top", enabled)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        self.show()

    def open_settings(self):
        dialog = Settings(self)
        style_settings(dialog)
        dialog.exec()


def run():
    app = QApplication(sys.argv)
    app.setOrganizationName("AtlasDesktop")
    app.setApplicationName("AtlasBeta")
    app.setDesktopFileName("atlas-beta")
    app.setApplicationVersion(VERSION)
    app.setWindowIcon(QIcon(str(ASSETS / "atlas.png")))
    for font in ASSETS.glob("Inter*.ttf"):
        QFontDatabase.addApplicationFont(str(font))
    folder = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation
        )
    )
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = QLockFile(str(folder / "atlas.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        QMessageBox.warning(
            None, "Atlas", "The beta profile is already open or unavailable."
        )
        return 1
    profile = QWebEngineProfile("AtlasBeta", app)
    profile.setPersistentStoragePath(str(folder / "profile"))
    profile.setPersistentCookiesPolicy(
        QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
    )
    profile.setHttpUserAgent(re.sub(r"QtWebEngine/\S+\s*", "", profile.httpUserAgent()))
    window = Atlas(profile)
    window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(run())
