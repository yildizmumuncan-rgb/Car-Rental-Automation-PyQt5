from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit,
                             QDialogButtonBox, QDateEdit, QHBoxLayout, QMessageBox, QWidget)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QIntValidator


class KiralamaDialog(QDialog):
    def __init__(self, arac_ucreti, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kiralama ve Müşteri Bilgileri")
        self.arac_ucreti = arac_ucreti

        self.setObjectName("kiralama_dialog")
        self.setFixedSize(400, 550)

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(12)
        self.layout.setContentsMargins(30, 30, 30, 30)

        h_layout_isim = QHBoxLayout()

        #bilgiler kullanıcıdan alınıyor
        self.layout.addWidget(QLabel("Müşteri Adı Soyadı:"))
        self.ad_soyad_txt = QLineEdit()
        self.ad_soyad_txt.setPlaceholderText("Ad-Soyad")
        self.layout.addWidget(self.ad_soyad_txt)

        self.layout.addLayout(h_layout_isim)

        self.layout.addWidget(QLabel("TC Kimlik No:"))
        self.tc_txt = QLineEdit()
        self.tc_txt.setValidator(QIntValidator())
        self.tc_txt.setPlaceholderText("11 Haneli TC Kimlik No")
        self.tc_txt.setMaxLength(11)
        self.layout.addWidget(self.tc_txt)

        self.layout.addSpacing(10)

        h_layout_tarih = QHBoxLayout()

        self.v_baslangic = QVBoxLayout()
        self.v_baslangic.addWidget(QLabel("Alış Tarihi:"))
        self.date_baslangic = QDateEdit(calendarPopup=True)
        self.date_baslangic.setDate(QDate.currentDate())
        self.v_baslangic.addWidget(self.date_baslangic)
        h_layout_tarih.addLayout(self.v_baslangic)


        self.v_bitis = QVBoxLayout()
        self.v_bitis.addWidget(QLabel("İade Tarihi:"))
        self.date_bitis = QDateEdit(calendarPopup=True)
        self.date_bitis.setDate(QDate.currentDate().addDays(1))
        self.v_bitis.addWidget(self.date_bitis)
        h_layout_tarih.addLayout(self.v_bitis)

        self.layout.addLayout(h_layout_tarih)
        self.layout.addSpacing(10)

        self.ucret_container = QWidget()
        self.ucret_container.setObjectName("ucret_kutusu")
        ucret_layout = QVBoxLayout(self.ucret_container)

        self.lbl_bilgi = QLabel("Toplam Ödenecek Tutar")
        self.lbl_bilgi.setAlignment(Qt.AlignCenter)
        self.lbl_bilgi.setStyleSheet("color: #007bff; font-size: 12px; font-weight: bold;")
        ucret_layout.addWidget(self.lbl_bilgi)

        self.ucret_label = QLabel("0 TL")
        self.ucret_label.setObjectName("fiyat_etiketi")
        self.ucret_label.setAlignment(Qt.AlignCenter)
        ucret_layout.addWidget(self.ucret_label)

        self.layout.addWidget(self.ucret_container)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.button(QDialogButtonBox.Ok).setText("Kiralamayı Tamamla")
        self.button_box.button(QDialogButtonBox.Cancel).setText("İptal")

        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        self.layout.addWidget(self.button_box)


        self.date_baslangic.dateChanged.connect(self.ucret_hesapla)
        self.date_bitis.dateChanged.connect(self.ucret_hesapla)

        self.ucret_hesapla()

    def ucret_hesapla(self):
        b_date = self.date_baslangic.date().toPyDate()
        e_date = self.date_bitis.date().toPyDate()

        if b_date >= e_date:
            self.ucret_label.setText("Hatalı Tarih!")
            return 0, 0

        gun_sayisi = (e_date - b_date).days
        toplam_ucret = gun_sayisi * self.arac_ucreti

        self.ucret_label.setText(f"{toplam_ucret} TL")
        return gun_sayisi, toplam_ucret

    #bilgileri json a yazar
    def get_data(self):
        gun_sayisi, toplam_ucret = self.ucret_hesapla()

        ad_soyad = self.ad_soyad_txt.text().strip()
        tc = self.tc_txt.text().strip()

        if not ad_soyad or not tc:
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen Ad, Soyad ve TC bilgilerini doldurun!")
            return None

        if gun_sayisi <= 0:
            QMessageBox.warning(self, "Hata", "Tarihleri kontrol edin!")
            return None

        return {
            "kiralayan": ad_soyad,
            "tc": tc,
            "baslangic": self.date_baslangic.date().toString("yyyy-MM-dd"),
            "bitis": self.date_bitis.date().toString("yyyy-MM-dd"),
            "ucret": toplam_ucret,
            "gun": gun_sayisi
        }