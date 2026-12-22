from pathlib import Path
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon


class Sidebar(QWidget):
    def __init__(self, window):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(72)
        self.setStyleSheet("""
        QPushButton{background:transparent;color:#e6dcff;border:none;border-radius:13px;font-size:23px}
        QPushButton:focus{border:1px solid #ad93f9}
        QPushButton:pressed{background:#8054d6}
        QLabel{color:#bbadcc;font-size:9px}""")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 15, 10, 15)
        for text, hint, action in [
            ("", "Atlas", window.show_whatsapp),
            ("↻", "Reload", window.browser.reload),
            ("+", "Zoom in", window.zoom_in),
            ("−", "Zoom out", window.zoom_out),
            ("☾", "Privacy Mode", window.toggle_privacy),
            ("⚙", "Settings", window.open_settings),
        ]:
            button = QPushButton(text)
            button.setFixedSize(50, 50)
            button.setToolTip(hint)
            button.setAccessibleName(hint)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(action)
            if not text:
                button.setIcon(QIcon(str(Path(__file__).with_name("atlas.png"))))
                button.setIconSize(QSize(44, 44))
            if hint == "Settings":
                layout.addStretch()
            layout.addWidget(button)
        label = QLabel("0.8.1 β1")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
