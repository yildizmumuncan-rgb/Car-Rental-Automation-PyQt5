"""Uygulamanın tüm onay / bilgi / uyarı pencereleri (QMessageBox yerine)."""
from PyQt5.QtCore import Qt, QPointF
from PyQt5.QtGui import QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                             QSizePolicy, QVBoxLayout, QWidget)

# tur: (ikon rengi, ikon zemini)
RENKLER = {
    "basari": ("#1E8E5A", "#DDF3E8"),
    "uyari": ("#B07800", "#FFF1CC"),
    "hata": ("#D64545", "#FDE4E1"),
    "tehlike": ("#D64545", "#FDE4E1"),
    "soru": ("#1F4E9C", "#E1EAF7"),
    "bilgi": ("#1F4E9C", "#E1EAF7"),
}


def yenile_stil(widget):
    """setProperty sonrası QSS'in yeniden uygulanması için."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)


class BildirimIkonu(QWidget):
    def __init__(self, tur, parent=None):
        super().__init__(parent)
        self.tur = tur
        self.setFixedSize(48, 48)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        renk, zemin = RENKLER.get(self.tur, RENKLER["soru"])
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(zemin))
        p.drawEllipse(0, 0, 48, 48)

        kalem = QPen(QColor(renk), 3.4)
        kalem.setCapStyle(Qt.RoundCap)
        kalem.setJoinStyle(Qt.RoundJoin)
        p.setPen(kalem)
        if self.tur == "basari":
            p.drawPolyline(QPointF(15, 25), QPointF(21.5, 31.5), QPointF(33, 18))
        elif self.tur == "hata":
            p.drawLine(QPointF(17, 17), QPointF(31, 31))
            p.drawLine(QPointF(31, 17), QPointF(17, 31))
        elif self.tur in ("uyari", "tehlike"):
            p.drawLine(QPointF(24, 14), QPointF(24, 27))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(renk))
            p.drawEllipse(QPointF(24, 34), 2.3, 2.3)
        elif self.tur == "bilgi":
            p.drawLine(QPointF(24, 22), QPointF(24, 34))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(renk))
            p.drawEllipse(QPointF(24, 15), 2.3, 2.3)
        else:  # soru
            f = QFont("Segoe UI")
            f.setPixelSize(26)
            f.setBold(True)
            p.setFont(f)
            p.drawText(self.rect(), Qt.AlignCenter, "?")


class BildirimDialog(QDialog):
    def __init__(self, parent, tur, baslik, mesaj, detaylar=None,
                 onay_metni="Tamam", iptal_metni=None, tehlike=False):
        super().__init__(parent)
        self.setObjectName("bildirim")
        self.setWindowTitle(baslik)
        self.setModal(True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setFixedWidth(460)

        ana = QVBoxLayout(self)
        ana.setContentsMargins(28, 26, 28, 22)
        ana.setSpacing(18)

        ust = QHBoxLayout()
        ust.setSpacing(16)
        ust.addWidget(BildirimIkonu(tur), 0, Qt.AlignTop)

        metinler = QVBoxLayout()
        metinler.setSpacing(6)
        lbl_baslik = QLabel(baslik)
        lbl_baslik.setObjectName("bildirim_baslik")
        lbl_baslik.setWordWrap(True)
        metinler.addWidget(lbl_baslik)
        if mesaj:
            lbl_mesaj = QLabel(mesaj)
            lbl_mesaj.setObjectName("bildirim_mesaj")
            lbl_mesaj.setWordWrap(True)
            lbl_mesaj.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
            metinler.addWidget(lbl_mesaj)
        ust.addLayout(metinler, 1)
        ana.addLayout(ust)

        if detaylar:
            kutu = QFrame()
            kutu.setObjectName("bildirim_detay")
            izgara = QGridLayout(kutu)
            izgara.setContentsMargins(18, 14, 18, 14)
            izgara.setHorizontalSpacing(18)
            izgara.setVerticalSpacing(8)
            izgara.setColumnStretch(1, 1)
            for satir, (etiket, deger) in enumerate(detaylar):
                e = QLabel(etiket)
                e.setObjectName("detay_etiket")
                d = QLabel(str(deger))
                d.setObjectName("detay_deger")
                d.setWordWrap(True)
                izgara.addWidget(e, satir, 0, Qt.AlignTop)
                izgara.addWidget(d, satir, 1)
            ana.addWidget(kutu)

        butonlar = QHBoxLayout()
        butonlar.setSpacing(10)
        butonlar.addStretch(1)
        self.btn_iptal = None
        if iptal_metni:
            self.btn_iptal = QPushButton(iptal_metni)
            self.btn_iptal.setObjectName("btn_iptal")
            self.btn_iptal.setCursor(Qt.PointingHandCursor)
            self.btn_iptal.clicked.connect(self.reject)
            butonlar.addWidget(self.btn_iptal)

        self.btn_onay = QPushButton(onay_metni)
        self.btn_onay.setObjectName("btn_tehlike" if tehlike else "btn_tamam")
        self.btn_onay.setCursor(Qt.PointingHandCursor)
        self.btn_onay.clicked.connect(self.accept)
        butonlar.addWidget(self.btn_onay)
        ana.addLayout(butonlar)

        # Silme gibi geri alınamaz işlemlerde Enter "Vazgeç"e basar
        varsayilan = self.btn_iptal if (tehlike and self.btn_iptal) else self.btn_onay
        varsayilan.setDefault(True)
        varsayilan.setFocus()


def bilgi(parent, baslik, mesaj="", detaylar=None, buton="Tamam"):
    BildirimDialog(parent, "basari", baslik, mesaj, detaylar, onay_metni=buton).exec_()


def detay(parent, baslik, mesaj="", detaylar=None, buton="Kapat"):
    BildirimDialog(parent, "bilgi", baslik, mesaj, detaylar, onay_metni=buton).exec_()


def uyari(parent, baslik, mesaj="", buton="Tamam"):
    BildirimDialog(parent, "uyari", baslik, mesaj, onay_metni=buton).exec_()


def hata(parent, baslik, mesaj="", buton="Tamam"):
    BildirimDialog(parent, "hata", baslik, mesaj, onay_metni=buton).exec_()


def onay(parent, baslik, mesaj, onay_metni="Evet", iptal_metni="Vazgeç", tehlike=False, detaylar=None):
    """True: kullanıcı onayladı."""
    tur = "tehlike" if tehlike else "soru"
    d = BildirimDialog(parent, tur, baslik, mesaj, detaylar, onay_metni, iptal_metni, tehlike)
    return d.exec_() == QDialog.Accepted
