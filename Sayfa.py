"""Uygulama içi tam ekran sayfa: üstte Geri butonu ve başlık, altında içerik. Esc tuşu da geri döner."""
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QShortcut, QVBoxLayout, QWidget


class Sayfa(QWidget):
    geri = pyqtSignal()

    def __init__(self, baslik, parent=None):
        super().__init__(parent)
        self.setObjectName("sayfa")
        self.setAttribute(Qt.WA_StyledBackground, True)

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        ust = QFrame()
        ust.setObjectName("sayfa_ust")
        ust_duzen = QHBoxLayout(ust)
        ust_duzen.setContentsMargins(24, 14, 32, 14)
        ust_duzen.setSpacing(16)

        self.geri_buton = QPushButton("←  Geri")
        self.geri_buton.setObjectName("geri_buton")
        self.geri_buton.setCursor(Qt.PointingHandCursor)
        self.geri_buton.setToolTip("Ana ekrana dön (Esc)")
        self.geri_buton.clicked.connect(self._geri_tikla)
        ust_duzen.addWidget(self.geri_buton)

        self.lbl_baslik = QLabel(baslik)
        self.lbl_baslik.setObjectName("sayfa_ust_baslik")
        ust_duzen.addWidget(self.lbl_baslik)
        ust_duzen.addStretch(1)
        self.ust_sag = QHBoxLayout()
        ust_duzen.addLayout(self.ust_sag)
        ana.addWidget(ust)

        govde_kutusu = QWidget()
        govde_kutusu.setObjectName("sayfa_govde")
        self.govde = QVBoxLayout(govde_kutusu)
        self.govde.setContentsMargins(32, 24, 32, 24)
        self.govde.setSpacing(14)
        ana.addWidget(govde_kutusu, 1)

        kisayol = QShortcut(QKeySequence(Qt.Key_Escape), self)
        kisayol.setContext(Qt.WidgetWithChildrenShortcut)
        kisayol.activated.connect(self._geri_tikla)

    def geri_istendi(self):
        """Alt sınıflar, kaydedilmemiş değişiklik varsa kullanıcıya sorup False dönebilir."""
        return True

    def _geri_tikla(self):
        if self.geri_istendi():
            self.geri.emit()