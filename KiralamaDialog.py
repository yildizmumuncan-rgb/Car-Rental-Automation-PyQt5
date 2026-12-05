from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit,
                             QDialogButtonBox, QDateEdit, QHBoxLayout, QWidget)
from PyQt5.QtCore import QDate, Qt, QRegExp
from PyQt5.QtGui import QRegExpValidator

from Bildirim import yenile_stil


class KiralamaDialog(QDialog):
    def __init__(self, arac_ucreti, arac_bilgi="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kiralama")
        self.arac_ucreti = arac_ucreti

        self.setObjectName("kiralama_dialog")
        self.setFixedSize(430, 590)

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(8)
        self.layout.setContentsMargins(32, 30, 32, 28)

        baslik = QLabel("Yeni kiralama")
        baslik.setObjectName("dialog_baslik")
        self.layout.addWidget(baslik)

        self.lbl_arac = QLabel(arac_bilgi)
        self.lbl_arac.setObjectName("dialog_arac")
        self.layout.addWidget(self.lbl_arac)
        self.layout.addSpacing(14)

        # müşteri bilgileri
        self.layout.addWidget(QLabel("Müşteri adı soyadı"))
        self.ad_soyad_txt = QLineEdit()
        self.ad_soyad_txt.setPlaceholderText("Ad Soyad")
        self.layout.addWidget(self.ad_soyad_txt)
        self.layout.addSpacing(4)

        self.layout.addWidget(QLabel("TC kimlik no"))
        self.tc_txt = QLineEdit()
        # QIntValidator 11 haneli sayıları kabul etmez, bu yüzden düzenli ifade kullanılıyor
        self.tc_txt.setValidator(QRegExpValidator(QRegExp(r"\d{0,11}"), self))
        self.tc_txt.setPlaceholderText("11 haneli TC kimlik no")
        self.tc_txt.setMaxLength(11)
        self.layout.addWidget(self.tc_txt)
        self.layout.addSpacing(4)

        h_layout_tarih = QHBoxLayout()
        h_layout_tarih.setSpacing(12)

        self.v_baslangic = QVBoxLayout()
        self.v_baslangic.addWidget(QLabel("Alış tarihi"))
        self.date_baslangic = QDateEdit(calendarPopup=True)
        self.date_baslangic.setDisplayFormat("dd.MM.yyyy")
        self.date_baslangic.setMinimumDate(QDate.currentDate())  # geçmişe kiralama yapılamaz
        self.date_baslangic.setDate(QDate.currentDate())
        self.v_baslangic.addWidget(self.date_baslangic)
        h_layout_tarih.addLayout(self.v_baslangic)

        self.v_bitis = QVBoxLayout()
        self.v_bitis.addWidget(QLabel("İade tarihi"))
        self.date_bitis = QDateEdit(calendarPopup=True)
        self.date_bitis.setDisplayFormat("dd.MM.yyyy")
        self.date_bitis.setMinimumDate(QDate.currentDate().addDays(1))  # en az 1 günlük kiralama
        self.date_bitis.setDate(QDate.currentDate().addDays(1))
        self.v_bitis.addWidget(self.date_bitis)
        h_layout_tarih.addLayout(self.v_bitis)

        self.layout.addLayout(h_layout_tarih)
        self.layout.addSpacing(16)

        # toplam tutar
        self.ucret_container = QWidget()
        self.ucret_container.setObjectName("ucret_kutusu")
        ucret_layout = QVBoxLayout(self.ucret_container)
        ucret_layout.setContentsMargins(16, 14, 16, 14)
        ucret_layout.setSpacing(2)

        self.lbl_bilgi = QLabel("Toplam tutar")
        self.lbl_bilgi.setObjectName("ucret_baslik")
        self.lbl_bilgi.setAlignment(Qt.AlignCenter)
        ucret_layout.addWidget(self.lbl_bilgi)

        self.ucret_label = QLabel("0 ₺")
        self.ucret_label.setObjectName("fiyat_etiketi")
        self.ucret_label.setAlignment(Qt.AlignCenter)
        ucret_layout.addWidget(self.ucret_label)

        self.layout.addWidget(self.ucret_container)

        # satır içi hata mesajı (pencere açmadan)
        self.lbl_hata = QLabel("")
        self.lbl_hata.setObjectName("dialog_hata")
        self.lbl_hata.setWordWrap(True)
        self.lbl_hata.hide()
        self.layout.addWidget(self.lbl_hata)
        self.layout.addStretch(1)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok = self.button_box.button(QDialogButtonBox.Ok)
        iptal = self.button_box.button(QDialogButtonBox.Cancel)
        ok.setText("Kiralamayı tamamla")
        ok.setObjectName("btn_tamam")
        iptal.setText("İptal")
        iptal.setObjectName("btn_iptal")
        ok.setCursor(Qt.PointingHandCursor)
        iptal.setCursor(Qt.PointingHandCursor)

        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        self.layout.addWidget(self.button_box)

        self.date_baslangic.dateChanged.connect(self._baslangic_degisti)
        self.date_baslangic.dateChanged.connect(self.ucret_hesapla)
        self.date_bitis.dateChanged.connect(self.ucret_hesapla)
        for alan in (self.ad_soyad_txt, self.tc_txt):
            alan.textChanged.connect(self._hata_temizle)
        for alan in (self.date_baslangic, self.date_bitis):
            alan.dateChanged.connect(self._hata_temizle)

        self.ucret_hesapla()

    # ---------------------------------------------------------------- hata gösterimi
    def _alanlar(self):
        return (self.ad_soyad_txt, self.tc_txt, self.date_baslangic, self.date_bitis)

    def _hata_goster(self, mesaj, alanlar):
        for a in alanlar:
            a.setProperty("hata", True)
            yenile_stil(a)
        self.lbl_hata.setText(mesaj)
        self.lbl_hata.show()
        alanlar[0].setFocus()

    def _hata_temizle(self, *_):
        for a in self._alanlar():
            if a.property("hata"):
                a.setProperty("hata", False)
                yenile_stil(a)
        self.lbl_hata.hide()

    def _baslangic_degisti(self, tarih):
        """İade tarihi her zaman alış tarihinden en az 1 gün sonra olur (gerekirse otomatik ilerler)."""
        self.date_bitis.setMinimumDate(tarih.addDays(1))

    def _tutar_hata_modu(self, hata):
        self.ucret_label.setProperty("hata", hata)
        yenile_stil(self.ucret_label)

    def ucret_hesapla(self):
        b_date = self.date_baslangic.date().toPyDate()
        e_date = self.date_bitis.date().toPyDate()

        if b_date >= e_date:
            self.ucret_label.setText("İade tarihi alıştan sonra olmalı")
            self._tutar_hata_modu(True)
            return 0, 0

        self._tutar_hata_modu(False)
        gun_sayisi = (e_date - b_date).days
        toplam_ucret = gun_sayisi * self.arac_ucreti

        self.ucret_label.setText(f"{toplam_ucret:,}".replace(",", ".") + " ₺")
        self.lbl_bilgi.setText(f"Toplam tutar ({gun_sayisi} gün)")
        return gun_sayisi, toplam_ucret

    # ---------------------------------------------------------------- doğrulama
    def dogrula(self):
        """Eksik/hatalı alan varsa pencere kapanmadan kutuları kırmızı yapar."""
        ad_soyad = self.ad_soyad_txt.text().strip()
        tc = self.tc_txt.text().strip()

        bos = []
        if not ad_soyad:
            bos.append(("ad soyad", self.ad_soyad_txt))
        if not tc:
            bos.append(("TC kimlik no", self.tc_txt))
        if bos:
            self._hata_goster("Şu alanlar boş: " + ", ".join(a for a, _ in bos) + ".", [k for _, k in bos])
            return False

        if len(tc) != 11:
            self._hata_goster(f"TC kimlik no 11 haneli olmalı ({len(tc)} hane girildi).", [self.tc_txt])
            return False

        if self.date_baslangic.date() < QDate.currentDate():
            self._hata_goster("Alış tarihi geçmişte olamaz.", [self.date_baslangic])
            return False

        gun_sayisi, _ = self.ucret_hesapla()
        if gun_sayisi <= 0:
            self._hata_goster("İade tarihi, alış tarihinden sonra olmalı.", [self.date_bitis])
            return False
        return True

    def accept(self):
        if self.dogrula():
            super().accept()

    # bilgileri json a yazar
    def get_data(self):
        gun_sayisi, toplam_ucret = self.ucret_hesapla()
        return {
            "kiralayan": self.ad_soyad_txt.text().strip(),
            "tc": self.tc_txt.text().strip(),
            "baslangic": self.date_baslangic.date().toString("yyyy-MM-dd"),
            "bitis": self.date_bitis.date().toString("yyyy-MM-dd"),
            "ucret": toplam_ucret,
            "gun": gun_sayisi
        }
