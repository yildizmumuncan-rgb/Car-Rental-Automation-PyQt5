"""Ortak görsel parçalar: renkler, biçimlendirme yardımcıları, plaka çizimi ve tablo hücre çizicileri."""
import re
from datetime import datetime

from PyQt5.QtCore import Qt, QRectF, QSize
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QStyle, QStyledItemDelegate, QWidget

# Renkler stil.qss ile aynı tutulur
MUREKKEP = "#17212B"
AMBER = "#F5B301"
PLAKA_MAVISI = "#1F4E9C"
SECIM = "#FFF3D1"
CIZGI = "#DDE2E7"


def plaka_bicimle(plaka):
    """34ABC123 -> 34 ABC 123 (sadece gösterim için)."""
    eslesme = re.match(r"^(\d{2})([A-Z]{1,3})(\d{1,4})$", (plaka or "").upper().replace(" ", ""))
    return " ".join(eslesme.groups()) if eslesme else (plaka or "")


def tarih_bicimle(metin):
    try:
        return datetime.strptime(metin, "%Y-%m-%d").strftime("%d.%m.%Y")
    except (TypeError, ValueError):
        return ""


def para_bicimle(tutar):
    try:
        return f"{int(tutar):,}".replace(",", ".") + " ₺"
    except (TypeError, ValueError):
        return "0 ₺"


def plaka_ciz(painter, rect, metin, punto=11):
    """Mavi TR şeritli, Türk plakası görünümünde bir plaka çizer."""
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    yol = QPainterPath()
    yol.addRoundedRect(rect, 5, 5)
    painter.fillPath(yol, QColor("#FFFFFF"))

    serit = QRectF(rect.left(), rect.top(), rect.height() * 0.68, rect.height())
    painter.setClipPath(yol)
    painter.fillRect(serit, QColor(PLAKA_MAVISI))
    painter.setClipping(False)

    painter.setPen(QColor("#FFFFFF"))
    f_tr = QFont("Segoe UI")
    f_tr.setPointSize(max(6, punto - 4))
    f_tr.setBold(True)
    painter.setFont(f_tr)
    painter.drawText(serit, Qt.AlignCenter, "TR")

    painter.setPen(QColor(MUREKKEP))
    f_plaka = QFont("Consolas")
    f_plaka.setStyleHint(QFont.Monospace)
    f_plaka.setPointSize(punto)
    f_plaka.setBold(True)
    painter.setFont(f_plaka)
    painter.drawText(QRectF(rect.left() + serit.width(), rect.top(), rect.width() - serit.width(), rect.height()),
                     Qt.AlignCenter, metin)

    painter.setPen(QPen(QColor(MUREKKEP), 1.6))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(yol)
    painter.restore()


def satir_zemini_ciz(painter, option):
    """Özel çizilen hücrelerde seçim rengi ve satır çizgisi."""
    if option.state & QStyle.State_Selected:
        painter.fillRect(option.rect, QColor(SECIM))
    r = option.rect
    painter.fillRect(r.left(), r.bottom(), r.width(), 1, QColor("#EEF1F4"))


class PlakaRozeti(QWidget):
    """Yan menüdeki marka işareti: bir plaka."""

    def __init__(self, metin, parent=None):
        super().__init__(parent)
        self.metin = metin
        self.setFixedSize(150, 38)

    def paintEvent(self, event):
        p = QPainter(self)
        plaka_ciz(p, QRectF(2, 2, self.width() - 4, self.height() - 4), self.metin, punto=12)


class PlakaDelegate(QStyledItemDelegate):
    """Plakayı gerçek bir Türk plakası gibi çizer."""

    def paint(self, painter, option, index):
        painter.save()
        satir_zemini_ciz(painter, option)
        painter.restore()
        rect = QRectF(option.rect.left() + 14, option.rect.center().y() - 15, 140, 30)
        plaka_ciz(painter, rect, plaka_bicimle(index.data()))

    def sizeHint(self, option, index):
        return QSize(170, 52)


class DurumDelegate(QStyledItemDelegate):
    """Durumu renkli hap (pill) olarak çizer."""
    RENKLER = {
        "müsait": ("#DDF3E8", "#14633F", "#1E8E5A"),
        "kirada": ("#FFE9B8", "#7A4B00", "#D99A00"),
    }

    def hap_bilgisi(self, deger):
        """(metin, zemin, yazı rengi, nokta rengi)"""
        durum = (deger or "").lower()
        zemin, yazi, nokta = self.RENKLER.get(durum, ("#E8EBEE", "#4A5561", "#8A97A6"))
        return (durum.capitalize() if durum else "Bilinmiyor"), zemin, yazi, nokta

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        satir_zemini_ciz(painter, option)

        metin, zemin, yazi, nokta = self.hap_bilgisi(index.data())

        font = QFont("Segoe UI")
        font.setPointSize(9)
        font.setBold(True)
        painter.setFont(font)
        genislik = QFontMetrics(font).horizontalAdvance(metin) + 40
        rect = QRectF(option.rect.left() + 8, option.rect.center().y() - 13, genislik, 26)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(zemin))
        painter.drawRoundedRect(rect, 13, 13)
        painter.setBrush(QColor(nokta))
        painter.drawEllipse(QRectF(rect.left() + 11, rect.center().y() - 4, 8, 8))
        painter.setPen(QColor(yazi))
        painter.drawText(QRectF(rect.left() + 24, rect.top(), rect.width() - 24, rect.height()),
                         Qt.AlignVCenter | Qt.AlignLeft, metin)
        painter.restore()

    def sizeHint(self, option, index):
        return QSize(130, 52)


class KaportaDelegate(DurumDelegate):
    """Kaporta özetini hap olarak çizer. Hücre metni: 'temiz', 'hasar:3' veya 'degisen:3'."""

    def hap_bilgisi(self, deger):
        tur, _, adet = (deger or "temiz").partition(":")
        if tur == "degisen":
            return f"{adet} parça hasarlı", "#FBD9D6", "#8E2A22", "#D64545"
        if tur == "hasar":
            return f"{adet} parça hasarlı", "#FFE9B8", "#7A4B00", "#D99A00"
        return "Hasarsız", "#DDF3E8", "#14633F", "#1E8E5A"


class IadeDurumDelegate(DurumDelegate):
    """Kiralama kaydının durumu. Hücre metni: 'aktif', 'zamaninda', 'erken:2' veya 'gec:3'."""

    def hap_bilgisi(self, deger):
        tur, _, gun = (deger or "").partition(":")
        if tur == "aktif":
            return "Kirada", "#FFE9B8", "#7A4B00", "#D99A00"
        if tur == "gec":
            return f"{gun} gün geç", "#FBD9D6", "#8E2A22", "#D64545"
        if tur == "erken":
            return f"{gun} gün erken", "#E1EAF7", "#1F4E9C", "#3C7DD9"
        return "Zamanında", "#DDF3E8", "#14633F", "#1E8E5A"