"""Kaporta durumu: üstten görünümlü, markasız bir araç şeması üzerinde parça parça hasar kaydı."""
from PyQt5.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF, QTransform
from PyQt5.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QScrollArea, QVBoxLayout, QWidget)

import Bildirim as B
from Bildirim import yenile_stil
from Sayfa import Sayfa

PARCALAR = [
    ("on_tampon", "Ön tampon"),
    ("kaput", "Kaput"),
    ("tavan", "Tavan"),
    ("bagaj", "Bagaj"),
    ("arka_tampon", "Arka tampon"),
    ("sol_on_camurluk", "Sol ön çamurluk"),
    ("sol_on_kapi", "Sol ön kapı"),
    ("sol_arka_kapi", "Sol arka kapı"),
    ("sol_arka_camurluk", "Sol arka çamurluk"),
    ("sag_on_camurluk", "Sağ ön çamurluk"),
    ("sag_on_kapi", "Sağ ön kapı"),
    ("sag_arka_kapi", "Sağ arka kapı"),
    ("sag_arka_camurluk", "Sağ arka çamurluk"),
]
PARCA_ADI = dict(PARCALAR)

# anahtar: (ad, dolgu rengi, yazı rengi)
DURUMLAR = {
    "orijinal": ("Orijinal", "#E4E9EE", "#17212B"),
    "cizik": ("Çizik", "#F5B301", "#17212B"),
    "ezik": ("Ezik", "#F08A3C", "#17212B"),
    "boyali": ("Boyalı", "#3C7DD9", "#FFFFFF"),
    "degisen": ("Değişen", "#D64545", "#FFFFFF"),
}


def kaporta_ozet(kaporta):
    """(hasarlı parça sayısı, değişen parça var mı)"""
    adet, degisen = 0, False
    for veri in (kaporta or {}).values():
        durum = veri.get("durum", "orijinal") if isinstance(veri, dict) else "orijinal"
        if durum in DURUMLAR and durum != "orijinal":
            adet += 1
            degisen = degisen or durum == "degisen"
    return adet, degisen


def _yuvarlak_dikdortgen(x, y, w, h, sol_ust=0, sag_ust=0, sag_alt=0, sol_alt=0):
    """Köşe yarıçapları ayrı ayrı verilebilen dikdörtgen yolu."""
    p = QPainterPath()
    p.moveTo(x + sol_ust, y)
    p.lineTo(x + w - sag_ust, y)
    if sag_ust:
        p.arcTo(x + w - 2 * sag_ust, y, 2 * sag_ust, 2 * sag_ust, 90, -90)
    p.lineTo(x + w, y + h - sag_alt)
    if sag_alt:
        p.arcTo(x + w - 2 * sag_alt, y + h - 2 * sag_alt, 2 * sag_alt, 2 * sag_alt, 0, -90)
    p.lineTo(x + sol_alt, y + h)
    if sol_alt:
        p.arcTo(x, y + h - 2 * sol_alt, 2 * sol_alt, 2 * sol_alt, 270, -90)
    p.lineTo(x, y + sol_ust)
    if sol_ust:
        p.arcTo(x, y, 2 * sol_ust, 2 * sol_ust, 180, -90)
    p.closeSubpath()
    return p


def _cokgen(noktalar):
    p = QPainterPath()
    p.addPolygon(QPolygonF([QPointF(x, y) for x, y in noktalar]))
    p.closeSubpath()
    return p


class KaportaCizimi(QWidget):
    """Tıklanabilir araç şeması (araç yukarı bakar, ön üstte)."""
    secildi = pyqtSignal(str)
    GEN, YUK = 360, 640

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setMinimumSize(300, 520)
        self.durumlar = {}
        self.secili = None
        self.uzerinde = None
        self.parcalar = self._parca_yollari()

    @staticmethod
    def _parca_yollari():
        r = _yuvarlak_dikdortgen
        return [
            ("on_tampon", r(84, 30, 192, 50, 46, 46, 8, 8)),
            ("kaput", r(118, 86, 124, 118, 14, 14, 6, 6)),
            ("tavan", r(124, 256, 112, 142, 14, 14, 14, 14)),
            ("bagaj", r(118, 448, 124, 98, 6, 6, 16, 16)),
            ("arka_tampon", r(84, 552, 192, 50, 8, 8, 46, 46)),
            ("sol_on_camurluk", r(72, 90, 42, 128, 24, 6, 6, 6)),
            ("sol_on_kapi", r(72, 222, 42, 108, 5, 5, 5, 5)),
            ("sol_arka_kapi", r(72, 334, 42, 108, 5, 5, 5, 5)),
            ("sol_arka_camurluk", r(72, 446, 42, 112, 5, 5, 6, 24)),
            ("sag_on_camurluk", r(246, 90, 42, 128, 6, 24, 6, 6)),
            ("sag_on_kapi", r(246, 222, 42, 108, 5, 5, 5, 5)),
            ("sag_arka_kapi", r(246, 334, 42, 108, 5, 5, 5, 5)),
            ("sag_arka_camurluk", r(246, 446, 42, 112, 5, 5, 24, 6)),
        ]

    def durumlari_ayarla(self, durumlar):
        self.durumlar = durumlar
        self.update()

    # ---------------------------------------------------------------- koordinat dönüşümü
    def _donusum(self):
        s = min(self.width() / self.GEN, self.height() / self.YUK)
        t = QTransform()
        t.translate((self.width() - self.GEN * s) / 2, (self.height() - self.YUK * s) / 2)
        t.scale(s, s)
        return t

    def _parca_bul(self, konum):
        ters, olur = self._donusum().inverted()
        if not olur:
            return None
        nokta = ters.map(QPointF(konum))
        for anahtar, yol in reversed(self.parcalar):
            if yol.contains(nokta):
                return anahtar
        return None

    # ---------------------------------------------------------------- fare
    def mouseMoveEvent(self, olay):
        anahtar = self._parca_bul(olay.pos())
        if anahtar != self.uzerinde:
            self.uzerinde = anahtar
            self.setCursor(Qt.PointingHandCursor if anahtar else Qt.ArrowCursor)
            self.setToolTip(PARCA_ADI.get(anahtar, ""))
            self.update()

    def leaveEvent(self, olay):
        self.uzerinde = None
        self.update()

    def mousePressEvent(self, olay):
        anahtar = self._parca_bul(olay.pos())
        if anahtar:
            self.secildi.emit(anahtar)

    # ---------------------------------------------------------------- çizim
    def paintEvent(self, olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setTransform(self._donusum())

        # tekerlekler ve aynalar (gövdenin arkasında)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#27323E"))
        for x in (56, 286):
            p.drawRoundedRect(QRectF(x, 118, 18, 62), 6, 6)
            p.drawRoundedRect(QRectF(x, 474, 18, 62), 6, 6)
        p.setBrush(QColor("#B8C2CC"))
        p.drawEllipse(QRectF(58, 226, 20, 14))
        p.drawEllipse(QRectF(282, 226, 20, 14))

        # gövde gölgesi
        p.setBrush(QColor(23, 33, 43, 28))
        p.drawRoundedRect(QRectF(78, 36, 204, 574), 40, 40)

        # parçalar
        etiketler = {"kaput": "Kaput", "tavan": "Tavan", "bagaj": "Bagaj",
                     "on_tampon": "Ön tampon", "arka_tampon": "Arka tampon"}
        yazi = QFont("Segoe UI")
        yazi.setPixelSize(12)
        yazi.setBold(True)
        for anahtar, yol in self.parcalar:
            durum = self.durumlar.get(anahtar, "orijinal")
            _, dolgu, yazi_rengi = DURUMLAR.get(durum, DURUMLAR["orijinal"])
            renk = QColor(dolgu)
            if anahtar == self.uzerinde:
                renk = renk.lighter(108)
            p.setBrush(renk)
            if anahtar == self.secili:
                p.setPen(QPen(QColor("#17212B"), 3))
            elif anahtar == self.uzerinde:
                p.setPen(QPen(QColor("#5B6673"), 2))
            else:
                p.setPen(QPen(QColor("#9AA6B2"), 1.4))
            p.drawPath(yol)
            if anahtar in etiketler:
                p.setPen(QColor(yazi_rengi))
                p.setFont(yazi)
                p.drawText(yol.boundingRect(), Qt.AlignCenter, etiketler[anahtar])

        # camlar (tıklanmaz, sadece görünüm)
        p.setPen(QPen(QColor("#9AA6B2"), 1.2))
        p.setBrush(QColor("#33475B"))
        p.drawPath(_cokgen([(122, 210), (238, 210), (232, 252), (128, 252)]))
        p.drawPath(_cokgen([(130, 402), (230, 402), (238, 442), (122, 442)]))

        # farlar ve stoplar
        p.setPen(QPen(QColor("#9AA6B2"), 1))
        p.setBrush(QColor("#FFF6D6"))
        p.drawRoundedRect(QRectF(100, 40, 38, 11), 5, 5)
        p.drawRoundedRect(QRectF(222, 40, 38, 11), 5, 5)
        p.setBrush(QColor("#C9393A"))
        p.drawRoundedRect(QRectF(100, 580, 38, 11), 5, 5)
        p.drawRoundedRect(QRectF(222, 580, 38, 11), 5, 5)

        # yön yazıları
        etiket = QFont("Segoe UI")
        etiket.setPixelSize(12)
        p.setFont(etiket)
        p.setPen(QColor("#8A97A6"))
        p.drawText(QRectF(0, 6, self.GEN, 18), Qt.AlignCenter, "Ön")
        p.drawText(QRectF(0, 616, self.GEN, 18), Qt.AlignCenter, "Arka")
        p.drawText(QRectF(4, 318, 40, 18), Qt.AlignCenter, "Sol")
        p.drawText(QRectF(self.GEN - 44, 318, 40, 18), Qt.AlignCenter, "Sağ")


class KaportaSayfa(Sayfa):
    kaydedildi = pyqtSignal(dict)

    def __init__(self, kaporta, arac_bilgi="", parent=None):
        super().__init__("Kaporta durumu", parent)

        # çalışma kopyası: geri dönülürse araç verisine dokunulmaz
        self.veri = {k: {"durum": "orijinal", "not": ""} for k, _ in PARCALAR}
        for k, v in (kaporta or {}).items():
            if k in self.veri and isinstance(v, dict):
                durum = v.get("durum", "orijinal")
                self.veri[k]["durum"] = durum if durum in DURUMLAR else "orijinal"
                self.veri[k]["not"] = str(v.get("not", "") or "")
        self.secili = None
        self._ilk_hal = self.get_data()

        ana = QHBoxLayout()
        ana.setSpacing(28)
        self.govde.addLayout(ana, 1)

        # sol: çizim
        sol = QFrame()
        sol.setObjectName("kaporta_cizim_alani")
        sol_duzen = QVBoxLayout(sol)
        sol_duzen.setContentsMargins(12, 12, 12, 12)
        self.cizim = KaportaCizimi()
        self.cizim.secildi.connect(self._parca_sec)
        sol_duzen.addWidget(self.cizim)
        ana.addWidget(sol, 1)

        # sağ: bilgi ve düzenleme
        sag = QVBoxLayout()
        sag.setSpacing(10)
        arac = QLabel(arac_bilgi)
        arac.setObjectName("kaporta_arac")
        sag.addWidget(arac)
        sag.addSpacing(6)

        kart = QFrame()
        kart.setObjectName("kaporta_kart")
        kart_duzen = QVBoxLayout(kart)
        kart_duzen.setContentsMargins(18, 16, 18, 16)
        kart_duzen.setSpacing(8)

        ipucu = QLabel("Seçili parça")
        ipucu.setObjectName("kaporta_etiket")
        kart_duzen.addWidget(ipucu)
        self.lbl_parca = QLabel("")
        self.lbl_parca.setObjectName("kaporta_parca")
        kart_duzen.addWidget(self.lbl_parca)

        self.grup = QButtonGroup(self)
        self.grup.setExclusive(True)
        self.chipler = {}
        for anahtar, (ad, _, _) in DURUMLAR.items():
            chip = QPushButton(ad)
            chip.setObjectName("durum_chip")
            chip.setProperty("durum", anahtar)
            chip.setCheckable(True)
            chip.setCursor(Qt.PointingHandCursor)
            chip.clicked.connect(lambda _, a=anahtar: self._durum_sec(a))
            self.grup.addButton(chip)
            self.chipler[anahtar] = chip
            kart_duzen.addWidget(chip)

        kart_duzen.addSpacing(4)
        self.not_kutusu = QLineEdit()
        self.not_kutusu.setPlaceholderText("Not ekle (örn. 2024 kazası, boya farkı var)")
        self.not_kutusu.textChanged.connect(self._not_degisti)
        kart_duzen.addWidget(self.not_kutusu)
        sag.addWidget(kart)

        # özet
        ozet_baslik = QHBoxLayout()
        self.lbl_ozet_baslik = QLabel("Özet")
        self.lbl_ozet_baslik.setObjectName("kaporta_ozet_baslik")
        ozet_baslik.addWidget(self.lbl_ozet_baslik)
        ozet_baslik.addStretch(1)
        sifirla = QPushButton("Hepsini orijinal yap")
        sifirla.setObjectName("btn_link")
        sifirla.setCursor(Qt.PointingHandCursor)
        sifirla.clicked.connect(self._hepsini_sifirla)
        ozet_baslik.addWidget(sifirla)
        sag.addLayout(ozet_baslik)

        kaydirma = QScrollArea()
        kaydirma.setObjectName("kaporta_ozet_alani")
        kaydirma.setWidgetResizable(True)
        kaydirma.setFrameShape(QFrame.NoFrame)
        kaydirma.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        icerik = QWidget()
        icerik.setObjectName("kaporta_ozet_icerik")
        icerik_duzen = QVBoxLayout(icerik)
        icerik_duzen.setContentsMargins(0, 0, 0, 0)
        self.lbl_ozet = QLabel("")
        self.lbl_ozet.setObjectName("kaporta_ozet")
        self.lbl_ozet.setWordWrap(True)
        self.lbl_ozet.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        icerik_duzen.addWidget(self.lbl_ozet)
        icerik_duzen.addStretch(1)
        kaydirma.setWidget(icerik)
        sag.addWidget(kaydirma, 1)

        butonlar = QHBoxLayout()
        butonlar.setSpacing(10)
        butonlar.addStretch(1)
        iptal = QPushButton("Vazgeç")
        iptal.setObjectName("btn_iptal")
        iptal.setCursor(Qt.PointingHandCursor)
        iptal.clicked.connect(self._geri_tikla)
        kaydet = QPushButton("Kaydet")
        kaydet.setObjectName("btn_tamam")
        kaydet.setCursor(Qt.PointingHandCursor)
        kaydet.clicked.connect(lambda: self.kaydedildi.emit(self.get_data()))
        butonlar.addWidget(iptal)
        butonlar.addWidget(kaydet)
        sag.addLayout(butonlar)

        sag_kutu = QWidget()
        sag_kutu.setFixedWidth(400)
        sag_kutu.setLayout(sag)
        sag.setContentsMargins(0, 0, 0, 0)
        ana.addWidget(sag_kutu)

        self._cizimi_yenile()
        self._parca_sec("kaput")

    # ---------------------------------------------------------------- olaylar
    def _parca_sec(self, anahtar):
        self.secili = anahtar
        self.cizim.secili = anahtar
        self.lbl_parca.setText(PARCA_ADI[anahtar])
        self.chipler[self.veri[anahtar]["durum"]].setChecked(True)
        self.not_kutusu.blockSignals(True)
        self.not_kutusu.setText(self.veri[anahtar]["not"])
        self.not_kutusu.blockSignals(False)
        self.cizim.update()

    def _durum_sec(self, durum):
        self.veri[self.secili]["durum"] = durum
        self._cizimi_yenile()

    def _not_degisti(self, metin):
        self.veri[self.secili]["not"] = metin.strip()
        self._ozeti_yenile()

    def _hepsini_sifirla(self):
        for v in self.veri.values():
            v["durum"] = "orijinal"
            v["not"] = ""
        self._parca_sec(self.secili)
        self._cizimi_yenile()

    def _cizimi_yenile(self):
        self.cizim.durumlari_ayarla({k: v["durum"] for k, v in self.veri.items()})
        self._ozeti_yenile()

    def _ozeti_yenile(self):
        satirlar = []
        for anahtar, ad in PARCALAR:
            v = self.veri[anahtar]
            if v["durum"] != "orijinal":
                satir = f"{ad}: {DURUMLAR[v['durum']][0]}"
                if v["not"]:
                    satir += f"  ({v['not']})"
                satirlar.append(satir)
        if satirlar:
            self.lbl_ozet_baslik.setText(f"Özet ({len(satirlar)} parça)")
            self.lbl_ozet.setText("\n".join(satirlar))
        else:
            self.lbl_ozet_baslik.setText("Özet")
            self.lbl_ozet.setText("Tüm parçalar orijinal.")

    # ---------------------------------------------------------------- sonuç
    def geri_istendi(self):
        if self.get_data() == self._ilk_hal:
            return True
        return B.onay(self, "Değişiklikler kaydedilmesin mi?",
                      "Kaporta durumunda kaydedilmemiş değişiklikler var. Çıkarsanız kaybolacak.",
                      onay_metni="Kaydetmeden çık", iptal_metni="Düzenlemeye dön", tehlike=True)

    def get_data(self):
        """Sadece orijinalden farklı veya notu olan parçalar kaydedilir."""
        return {k: dict(v) for k, v in self.veri.items() if v["durum"] != "orijinal" or v["not"]}