"""Araç iade penceresi: gecikme / erken dönüş farkını ve ek ücreti hesaplayıp tahsilat tutarını gösterir."""
from datetime import date

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QIntValidator
from PyQt5.QtWidgets import (QDateEdit, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QVBoxLayout, QWidget)

from Bildirim import yenile_stil
from Gorsel import para_bicimle, tarih_bicimle
from Hesaplama import iade_hesapla, kural_metni, tarih


class IadeDialog(QDialog):
    def __init__(self, kayit, arac_bilgi, parent=None):
        super().__init__(parent)
        self.setObjectName("iade_dialog")
        self.setWindowTitle("Aracı iade al")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setFixedWidth(500)

        self.kayit = kayit
        self.baslangic = tarih(kayit["baslangic"])
        self.bitis = tarih(kayit["bitis"])
        self.gunluk = kayit["gunluk_ucret"]
        self.hesap = None

        ana = QVBoxLayout(self)
        ana.setContentsMargins(32, 28, 32, 24)
        ana.setSpacing(10)

        baslik = QLabel("Aracı iade al")
        baslik.setObjectName("iade_baslik")
        ana.addWidget(baslik)
        arac = QLabel(arac_bilgi)
        arac.setObjectName("iade_arac")
        ana.addWidget(arac)
        ana.addSpacing(6)

        # kiralama özeti
        kutu = QFrame()
        kutu.setObjectName("bildirim_detay")
        self.izgara = QGridLayout(kutu)
        self.izgara.setContentsMargins(18, 14, 18, 14)
        self.izgara.setHorizontalSpacing(18)
        self.izgara.setVerticalSpacing(7)
        self.izgara.setColumnStretch(1, 1)
        self.degerler = {}
        satirlar = [
            ("kiraci", "Kiracı"),
            ("donem", "Planlanan dönem"),
            ("odenen", "Başlangıçta ödenen"),
            ("kullanilan", "Kullanılan gün"),
            ("gec", "Geç iade ücreti"),
            ("erken", "Kullanılmayan günlerin iadesi"),
            ("ek", "Ek ücret"),
        ]
        for sira, (anahtar, etiket) in enumerate(satirlar):
            e = QLabel(etiket)
            e.setObjectName("detay_etiket")
            d = QLabel("")
            d.setObjectName("detay_deger")
            d.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.izgara.addWidget(e, sira, 0)
            self.izgara.addWidget(d, sira, 1)
            self.degerler[anahtar] = d
        ana.addWidget(kutu)
        ana.addSpacing(4)

        # iade tarihi
        tarih_satiri = QHBoxLayout()
        lbl = QLabel("Teslim alınan tarih")
        lbl.setObjectName("iade_etiket")
        tarih_satiri.addWidget(lbl)
        tarih_satiri.addStretch(1)
        self.date_iade = QDateEdit(calendarPopup=True)
        self.date_iade.setDisplayFormat("dd.MM.yyyy")
        bugun = max(date.today(), self.baslangic)
        self.date_iade.setMinimumDate(QDate(self.baslangic.year, self.baslangic.month, self.baslangic.day))
        self.date_iade.setMaximumDate(QDate(bugun.year, bugun.month, bugun.day))
        self.date_iade.setDate(QDate(bugun.year, bugun.month, bugun.day))
        self.date_iade.setFixedWidth(170)
        self.date_iade.dateChanged.connect(self._hesapla)
        tarih_satiri.addWidget(self.date_iade)
        ana.addLayout(tarih_satiri)

        self.lbl_durum = QLabel("")
        self.lbl_durum.setObjectName("iade_durum")
        ana.addWidget(self.lbl_durum)

        # ek ücret
        lbl_ek = QLabel("Ek ücret (hasar, yakıt vb.)")
        lbl_ek.setObjectName("iade_etiket")
        ana.addWidget(lbl_ek)
        self.ek_ucret = QLineEdit()
        self.ek_ucret.setPlaceholderText("Tutar (₺), yoksa boş bırakın")
        self.ek_ucret.setValidator(QIntValidator(0, 99999, self))
        self.ek_ucret.textChanged.connect(self._hesapla)
        ana.addWidget(self.ek_ucret)
        self.ek_not = QLineEdit()
        self.ek_not.setPlaceholderText("Ek ücret açıklaması (isteğe bağlı)")
        ana.addWidget(self.ek_not)
        ana.addSpacing(6)

        # sonuç
        self.sonuc_kutusu = QWidget()
        self.sonuc_kutusu.setObjectName("ucret_kutusu")
        sonuc = QVBoxLayout(self.sonuc_kutusu)
        sonuc.setContentsMargins(16, 14, 16, 14)
        sonuc.setSpacing(2)
        self.lbl_sonuc_baslik = QLabel("")
        self.lbl_sonuc_baslik.setObjectName("iade_sonuc_baslik")
        self.lbl_sonuc_baslik.setAlignment(Qt.AlignCenter)
        self.lbl_sonuc_tutar = QLabel("")
        self.lbl_sonuc_tutar.setObjectName("iade_sonuc_tutar")
        self.lbl_sonuc_tutar.setAlignment(Qt.AlignCenter)
        sonuc.addWidget(self.lbl_sonuc_baslik)
        sonuc.addWidget(self.lbl_sonuc_tutar)
        ana.addWidget(self.sonuc_kutusu)

        kural = QLabel(kural_metni())
        kural.setObjectName("iade_kural")
        kural.setWordWrap(True)
        ana.addWidget(kural)
        ana.addSpacing(4)

        butonlar = QHBoxLayout()
        butonlar.setSpacing(10)
        butonlar.addStretch(1)
        iptal = QPushButton("Vazgeç")
        iptal.setObjectName("btn_iptal")
        iptal.setCursor(Qt.PointingHandCursor)
        iptal.clicked.connect(self.reject)
        tamam = QPushButton("İadeyi tamamla")
        tamam.setObjectName("btn_tamam")
        tamam.setCursor(Qt.PointingHandCursor)
        tamam.setDefault(True)
        tamam.clicked.connect(self.accept)
        butonlar.addWidget(iptal)
        butonlar.addWidget(tamam)
        ana.addLayout(butonlar)

        self.degerler["kiraci"].setText(kayit.get("kiralayan") or "-")
        self.degerler["donem"].setText(
            f'{tarih_bicimle(kayit["baslangic"])} - {tarih_bicimle(kayit["bitis"])} ({kayit["gun"]} gün)')
        self.degerler["odenen"].setText(para_bicimle(kayit["planlanan_tutar"]))
        self._hesapla()

    # ---------------------------------------------------------------- hesap
    def _iade_tarihi(self):
        q = self.date_iade.date()
        return date(q.year(), q.month(), q.day())

    def _hesapla(self, *_):
        ek = int(self.ek_ucret.text() or 0)
        h = iade_hesapla(self.baslangic, self.bitis, self._iade_tarihi(), self.gunluk, ek)
        self.hesap = h

        self.degerler["kullanilan"].setText(f'{h["gercek_gun"]} gün (planlanan {h["planlanan_gun"]})')
        self.degerler["gec"].setText(f'+ {para_bicimle(h["gec_ucret"])}  ({h["gec_gun"]} gün)' if h["gec_gun"] else "-")
        self.degerler["erken"].setText(
            f'- {para_bicimle(h["iade_tutari"])}  ({h["erken_gun"]} gün)' if h["erken_gun"] else "-")
        self.degerler["ek"].setText(f'+ {para_bicimle(ek)}' if ek else "-")

        durum_metni = {"zamaninda": "Zamanında iade",
                       "erken": f'{h["erken_gun"]} gün erken iade',
                       "gec": f'{h["gec_gun"]} gün geç iade'}[h["durum"]]
        self.lbl_durum.setText(durum_metni)
        self.lbl_durum.setProperty("tur", h["durum"])
        yenile_stil(self.lbl_durum)

        fark = h["odeme_farki"]
        if fark > 0:
            tur, baslik = "tahsil", "Müşteriden tahsil edilecek"
        elif fark < 0:
            tur, baslik = "iade", "Müşteriye iade edilecek"
        else:
            tur, baslik = "sifir", "Ek ödeme yok"
        self.lbl_sonuc_baslik.setText(baslik)
        self.lbl_sonuc_tutar.setText(para_bicimle(abs(fark)) if fark else "0 ₺")
        self.lbl_sonuc_tutar.setProperty("tur", tur)
        yenile_stil(self.lbl_sonuc_tutar)

    def get_data(self):
        return {"iade_tarihi": self._iade_tarihi().isoformat(), "hesap": self.hesap,
                "ek_not": self.ek_not.text().strip()}
