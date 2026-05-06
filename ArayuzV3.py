import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QWidget, QVBoxLayout, QLabel, QHBoxLayout, \
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QPushButton, QDialog, QGroupBox, QFrame, QSpacerItem, \
    QSizePolicy
from PyQt5.QtGui import QIntValidator, QFont
import traceback

from VeriYoneticisi import veri_yukle, veri_kaydet
from KiralamaDialog import KiralamaDialog

from RaporDialogV2 import RaporDialog

class AracKiralamaUygulama(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Araç Kiralama Yönetimi")
        self.setGeometry(100, 100, 950, 700)

        self.merkez_widget = QWidget(self)
        self.setCentralWidget(self.merkez_widget)
        self.ana_layout = QHBoxLayout(self.merkez_widget)

        self.islem_layout = QVBoxLayout()
        self.islem_layout.addStretch(1)

        self.sidebar_frame=QFrame()
        self.sidebar_frame.setFixedWidth(230)
        self.sidebar_frame.setStyleSheet("QFrame { background-color: #ffffff; border-right: 2px solid #dfe6e9; border: 0,3px solid black; }")

        self.sidebar_layout = QVBoxLayout(self.sidebar_frame)

        #İşlemler başlık
        self.sidebar_header=QLabel("Islemler")
        self.sidebar_header.setObjectName("sidebar_ust_baslik")
        self.sidebar_layout.addWidget(self.sidebar_header)

        self.header_line = QFrame()
        self.header_line.setFrameShape(QFrame.HLine)
        self.header_line.setFrameShadow(QFrame.Plain)
        self.header_line.setStyleSheet("color: #dfe6e9; border: 1px solid #dfe6e9;")
        self.sidebar_layout.addWidget(self.header_line)

        self.sidebar_layout.addSpacing(10)

        self.sidebar_layout.addStretch(1)

        buton_stili = """
                    QPushButton {
                        border: none;
                        color: white;
                        font-size: 14px;
                        text-align: center;
                        padding: 10px;
                    }
                    QPushButton:hover {
                        text-decoration: underline;
                    }
                """

        self.frame_kirala=QFrame()
        self.frame_kirala.setFixedSize(200, 60)
        self.frame_kirala.setStyleSheet("QFrame { border: 1px solid white; border-radius: 5px; }")
        self.layout_kirala=QVBoxLayout(self.frame_kirala)
        self.layout_kirala.setContentsMargins(5, 5, 5, 5)
        self.kirala_buton = QPushButton("Kiralama Başlat")
        self.kirala_buton.setStyleSheet(buton_stili)
        self.kirala_buton.setFixedSize(175,45)
        self.kirala_buton.clicked.connect(self.kiralama_baslat)# metodu asagida
        self.layout_kirala.addWidget(self.kirala_buton)
        self.sidebar_layout.addWidget(self.frame_kirala)
        self.sidebar_layout.addStretch(0)

        self.frame_iade=QFrame()
        self.frame_iade.setFixedSize(200, 60)
        self.frame_iade.setStyleSheet("QFrame { border: 1px solid white; border-radius: 5px; }")
        self.layout_iade=QVBoxLayout(self.frame_iade)
        self.layout_iade.setContentsMargins(5, 5, 5, 5)
        self.iade_buton = QPushButton("Aracı İade Et")
        self.iade_buton.setStyleSheet(buton_stili)
        self.iade_buton.setFixedSize(175,45)
        self.iade_buton.clicked.connect(self.arac_iade_et)# metod asagida
        self.layout_iade.addWidget(self.iade_buton)
        self.sidebar_layout.addWidget(self.frame_iade)
        self.sidebar_layout.addStretch(0)

        self.frame_sil = QFrame()
        self.frame_sil.setFixedSize(200, 60)
        self.frame_sil.setStyleSheet("QFrame { border: 1px solid white; border-radius: 5px; }")
        self.layout_sil = QVBoxLayout(self.frame_sil)
        self.layout_sil.setContentsMargins(5, 5, 5, 5)
        self.sil_buton = QPushButton("Aracı Sil")
        self.sil_buton.setStyleSheet(buton_stili)
        self.sil_buton.setFixedSize(175,45)
        self.sil_buton.clicked.connect(self.arac_sil)# metod asagida
        self.layout_sil.addWidget(self.sil_buton)
        self.sidebar_layout.addWidget(self.frame_sil)
        self.sidebar_layout.addStretch(0)

        self.frame_rapor = QFrame()
        self.frame_rapor.setFixedSize(200, 60)
        self.frame_rapor.setStyleSheet("QFrame { border: 1px solid white; border-radius: 5px; }")
        self.layout_rapor = QVBoxLayout(self.frame_rapor)
        self.layout_rapor.setContentsMargins(5, 5, 5, 5)
        self.btn_rapor = QPushButton("Rapor ve Analiz")
        self.btn_rapor.setStyleSheet(buton_stili)
        self.btn_rapor.setFixedSize(175,45)
        self.btn_rapor.clicked.connect(self.rapor_penceresi_ac)# metod asagida
        self.layout_rapor.addWidget(self.btn_rapor)
        self.sidebar_layout.addWidget(self.frame_rapor)
        self.sidebar_layout.addStretch(0)

        self.kirala_buton.setObjectName("yan_buton")
        self.iade_buton.setObjectName("yan_buton")
        self.sil_buton.setObjectName("yan_buton")
        self.btn_rapor.setObjectName("yan_buton")

        self.sidebar_layout.addStretch(10)


        self.ana_layout.addWidget(self.sidebar_frame)

        self.sag_layout = QVBoxLayout()

        self.arac_listesi = veri_yukle()

        self.groupBox_aracEkle = QGroupBox(self)
        self.groupBox_aracEkle.setTitle("Yeni Araç Ekleme")
        self.vlayout_groupbox = QVBoxLayout(self.groupBox_aracEkle)

        self.form_hlayout = QHBoxLayout()

        # plaka ekleme
        self.plaka_text = QLineEdit()
        self.plaka_text.setPlaceholderText("Plaka")
        self.form_hlayout.addWidget(self.plaka_text)

        #marka ekleme
        self.marka_text = QLineEdit()
        self.marka_text.setPlaceholderText("Marka")
        self.form_hlayout.addWidget(self.marka_text)

        # model ekleme
        self.model_text = QLineEdit()
        self.model_text.setPlaceholderText("Model")
        self.form_hlayout.addWidget(self.model_text)

        # gunluk ucret ekleme
        self.ucret_text = QLineEdit()
        self.ucret_text.setPlaceholderText("Günlük Ücret (TL)")
        self.ucret_text.setValidator(QIntValidator(0, 99999, self.merkez_widget))
        self.form_hlayout.addWidget(self.ucret_text)

        self.vlayout_groupbox.addLayout(self.form_hlayout)

        self.buton_ekle = QPushButton("Araç Ekle")
        self.buton_ekle.setStyleSheet("Color: blue; padding: 10px; font-size: 14px; ")
        self.buton_ekle.clicked.connect(self.arac_ekle)
        self.vlayout_groupbox.addWidget(self.buton_ekle)

        self.sag_layout.addWidget(self.groupBox_aracEkle)

        self.search_hlayout = QHBoxLayout()
        self.label_hizliAra = QLabel("Hızlı Ara (Plaka, Marka, Model, Durum):")
        self.search_hlayout.addWidget(self.label_hizliAra)

        self.txt_arama = QLineEdit()
        self.txt_arama.setPlaceholderText("Arama yapın...")
        self.txt_arama.textChanged.connect(self.filtrele_araclar)
        self.search_hlayout.addWidget(self.txt_arama)

        self.sag_layout.addLayout(self.search_hlayout)

        self.arac_tablosu = QTableWidget()
        self.sag_layout.addWidget(self.arac_tablosu)

        self.ana_layout.addLayout(self.sag_layout)

        # tabloyu oluşturan metod
        self.tabloyu_hazirla()
        # tabloya veri yazan metod
        self.verileri_tabloya_yuke()

    # tabloyu oluşturan metod
    def tabloyu_hazirla(self):
        sutun_baslik = ["PLAKA", "MARKA", "MODEL", "GUNLUK UCRET", "DURUM"]
        self.arac_tablosu.setColumnCount(len(sutun_baslik))
        self.arac_tablosu.setHorizontalHeaderLabels(sutun_baslik)

        font = QFont()
        font.setBold(True)
        self.arac_tablosu.horizontalHeader().setFont(font)

        self.arac_tablosu.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    # tabloya veri yazan metod
    def verileri_tabloya_yuke(self, liste_to_use=None):
        if liste_to_use is None:
            liste_to_use = self.arac_listesi

        self.arac_tablosu.setRowCount(len(liste_to_use))

        for satir_index, arac in enumerate(liste_to_use):
            veriler = [
                arac.get("plaka", ""),
                arac.get("marka", ""),
                arac.get("model", ""),
                f'{arac.get("ucret", "0")}',
                arac.get("durum", "Bilinmiyor")
            ]
            for sutun_index, veri in enumerate(veriler):
                item = QTableWidgetItem(veri)
                self.arac_tablosu.setItem(satir_index, sutun_index, item)


    def closeEvent(self, event):
        veri_kaydet(self.arac_listesi)
        QMessageBox.information(self, "Kaydedildi", "Verileriniz Basariyla Kaydedildi")
        event.accept()

    def plaka_kontrol(self,plaka):
        plaka = plaka.upper().replace(" ", "")
        harfler = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'R', 'S', 'T', 'U',
                   'V', 'Y', 'Z']
        if len(plaka) < 4:
            return False, "Plaka çok kısa!"
        try:
            il_kodu_str = plaka[:2]
            if not il_kodu_str.isdigit():
                return False, "Plaka rakamla (il kodu) başlamalıdır!"
            il_kodu = int(il_kodu_str)
            if il_kodu < 1 or il_kodu > 81:
                return False, f"Geçersiz il kodu: {il_kodu}. (01-81 arası olmalı)!"
            if plaka[2].isdigit():
                return False, "İl kodu 2 haneden fazla olamaz (Örn: 100 geçersizdir)!"
            takip = 2
            harf_kodu = ""
            while takip < len(plaka) and plaka[takip] in harfler:
                harf_kodu += plaka[takip]
                takip += 1
                if len(harf_kodu) > 3: break
            if not harf_kodu:
                return False, "İl kodundan hemen sonra harf grubu gelmelidir!"
            sayi_kodu = plaka[takip:]
            if not sayi_kodu:
                return False, "Harf grubundan sonra sayı gelmelidir!"
            if not sayi_kodu.isdigit():
                return False, "Plakanın sonu sadece rakam olmalıdır!"
            return True, "Geçerli"
        except Exception:
            return False, "Plaka formatı hatalı!"


    def arac_ekle(self):
        try:
            plaka = self.plaka_text.text().strip()

            gecerli, mesaj = self.plaka_kontrol(plaka)
            if not gecerli:
                QMessageBox.critical(self, "Hatalı Plaka", mesaj)
                return

            if any(arac['plaka'] == plaka for arac in self.arac_listesi):
                QMessageBox.warning(self, "Hata", "Bu araç zaten kayıtlı!")
                return

            marka = self.marka_text.text().strip()
            model = self.model_text.text().strip()
            string_ucret = self.ucret_text.text().strip()

            if not plaka or not marka or not model or not string_ucret:
                QMessageBox.warning(self, "Uyari", "Lutfen tum verileri girin!")
                return
            if any(arac['plaka'] == plaka for arac in self.arac_listesi):
                QMessageBox.warning(self, "Hata", "Bu arac zaten sistemde kayitli!")
                return
            try:
                int_ucret = int(string_ucret)
                if int_ucret <= 0:
                    QMessageBox.critical(self, "Hata", "Gunluk ucret sifirdan kucuk olamaz")
                    return
            except ValueError:
                QMessageBox.critical(self, "Hata", "Gecerli bir gunluk ucret girin")
                return

            yeni_arac = {
                'plaka': plaka,
                'marka': marka,
                'model': model,
                'ucret': int_ucret,
                'durum': "müsait",
                'kiralayan': None,
                'baslangic_tarihi': None,
                'bitis_tarihi': None
            }
            self.arac_listesi.append(yeni_arac)

            self.verileri_tabloya_yuke()

            self.plaka_text.clear()
            self.marka_text.clear()
            self.ucret_text.clear()
            self.model_text.clear()

            QMessageBox.information(self, "Basarili", str(plaka) + " plakali arac basariyla eklendi")

        except Exception as e:
            QMessageBox.critical(self, "Kritik Hata", f"Beklenmeyen bir hata oluştu: {e}")
            traceback.print_exc()

    def kiralama_baslat(self):
        arac_index, tablo_satir = self.secili_arac()

        if arac_index is None:
            return
        secili_arac = self.arac_listesi[arac_index]

        if secili_arac["durum"] != "müsait":
            QMessageBox.warning(self, "Hata", "Bu araç şu anda kullanımda")
            return

        dialog = KiralamaDialog(arac_ucreti=secili_arac["ucret"], parent=self)

        if dialog.exec_() == QDialog.Accepted:
            kiralama_data = dialog.get_data()
            if kiralama_data:
                secili_arac["durum"] = "kirada"
                secili_arac["kiralayan"] = kiralama_data["kiralayan"]
                secili_arac["tc_no"] = kiralama_data["tc"]
                secili_arac["baslangic_tarihi"] = kiralama_data["baslangic"]
                secili_arac["bitis_tarihi"] = kiralama_data["bitis"]

                self.verileri_tabloya_yuke()

                bilgi_mesaji = (f"ARAÇ KİRALANDI!\n\n"
                                f"Müşteri: {kiralama_data['kiralayan']}\n"
                                f"TC No: {kiralama_data['tc']}\n"
                                f"Tutar: {kiralama_data['ucret']} TL")

                msg = QMessageBox(self)
                msg.setWindowTitle("İşlem Başarılı")
                msg.setText(bilgi_mesaji)
                msg.setIcon(QMessageBox.Information)

                layout = msg.layout()
                spacer = QSpacerItem(100, 0, QSizePolicy.Minimum, QSizePolicy.Expanding)
                layout.addItem(spacer, layout.rowCount(), 0, 1, layout.columnCount())

                msg.exec_()

    def arac_iade_et(self):
        try:
            arac_index, tablo_satir = self.secili_arac()

            if arac_index is None:
                return
            secili_arac = self.arac_listesi[arac_index]

            if secili_arac["durum"] != "kirada":
                QMessageBox.warning(self, "Uyarı", "Bu araç zaten kirada değil")
                return

            onay = QMessageBox.question(self, "İade Onayı",
                                        "Bu aracı iade almak istiyor musunuz?",
                                        QMessageBox.Yes | QMessageBox.No)

            if onay == QMessageBox.No:
                return

            secili_arac["durum"] = "müsait"
            secili_arac["kiralayan"] = None
            secili_arac["tc_no"] = None
            secili_arac["baslangic_tarihi"] = None
            secili_arac["bitis_tarihi"] = None

            self.verileri_tabloya_yuke()

            QMessageBox.information(self, "Başarılı", "Araç başarıyla iade alındı.")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"İade işlemi sırasında hata oluştu: {e}")
            traceback.print_exc()

    def arac_sil(self):
        try:
            arac_index, tablo_satir = self.secili_arac()
            if arac_index is None:
                return
            secili_arac = self.arac_listesi[arac_index]
            plaka = secili_arac["plaka"]
            model = secili_arac["model"]

            onay = QMessageBox.question(self, "Silme Onayi", "Araci silmek istediginize emin misiniz?",
                                        QMessageBox.Yes | QMessageBox.No)
            if onay == QMessageBox.No:
                return
            if secili_arac["durum"] == "kirada":
                QMessageBox.warning(self, "Hata", "Bu arac kirada")
                return
            del self.arac_listesi[arac_index]
            self.verileri_tabloya_yuke()
            QMessageBox.information(self, "Basarili", str(plaka) + " plakali " + str(model) + " listeden silindi")
        except Exception as e:
            QMessageBox.critical(self, "Hata", "Silme islemi sirasinda hata olustu")
            traceback.print_exc()


    def secili_arac(self):
        secili_satirlar = self.arac_tablosu.selectionModel().selectedRows()

        if not secili_satirlar:
            QMessageBox.warning(self, "Uyari", "Lutfen bir arac secin!")
            return None, None
        satir_index = secili_satirlar[0].row()
        plaka_item = self.arac_tablosu.item(satir_index, 0)

        if plaka_item is None:
            QMessageBox.critical(self, "Hata", "Secili satirda plaka belirtilmemis")
            return None, None
        plaka = plaka_item.text()
        for arac_index, arac in enumerate(self.arac_listesi):
            if arac["plaka"] == plaka:
                return arac_index, satir_index
        return None, None


    def rapor_penceresi_ac(self):
        dialog = RaporDialog(self.arac_listesi, parent=self)
        dialog.exec_()


    def filtrele_araclar(self):
        arama_metni = self.txt_arama.text().strip().lower()

        filtreli_liste = [
            arac for arac in self.arac_listesi
            if arama_metni in arac.get("plaka", "").lower() or
               arama_metni in arac.get("marka", "").lower() or
               arama_metni in arac.get("model", "").lower() or
               arama_metni in arac.get("durum", "").lower()
        ]

        self.verileri_tabloya_yuke(filtreli_liste)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    try:
        with open("stil.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("Uyarı: stil.qss dosyası bulunamadı.")

    window = AracKiralamaUygulama()
    window.show()
    sys.exit(app.exec_())