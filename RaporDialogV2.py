import matplotlib
matplotlib.use('Qt5Agg')

from PyQt5.QtWidgets import QVBoxLayout, QLabel, QDialog, QHBoxLayout, QComboBox, QWidget
from PyQt5.QtCore import Qt

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)


class RaporDialog(QDialog):
    def __init__(self, arac_listesi, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Raporlama ve Analiz Paneli")
        self.setGeometry(200, 200, 750, 600)
        self.setModal(True)

        self.arac_listesi = arac_listesi

        self.layout = QVBoxLayout(self)

        ust_layout = QHBoxLayout()
        lbl = QLabel("Rapor Türü:")
        self.cmb = QComboBox()
        self.cmb.addItems([
            "Genel İstatistikler",
            "Kirada Olanlar",
            "Müsait Olanlar",
            "Gelir Analizi"
        ])
        self.cmb.currentIndexChanged.connect(self.verileri_goster)

        ust_layout.addWidget(lbl)
        ust_layout.addWidget(self.cmb)
        ust_layout.addStretch()

        self.layout.addLayout(ust_layout)

        self.lbl_sonuc = QLabel("")
        self.lbl_sonuc.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.lbl_sonuc)

        self.grafik_widget = QWidget()
        self.grafik_layout = QVBoxLayout(self.grafik_widget)
        self.layout.addWidget(self.grafik_widget)

        self.verileri_goster()

    def grafikleri_temizle(self):
        while self.grafik_layout.count():
            item = self.grafik_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def verileri_goster(self):
        self.grafikleri_temizle()
        secim = self.cmb.currentText()

        canvas = MplCanvas(self)
        ax = canvas.axes

        if secim == "Genel İstatistikler":
            veriler = self.arac_listesi
            self.lbl_sonuc.setText(f"Sistemdeki Toplam Araç: {len(veriler)}")
        elif secim == "Kirada Olanlar":
            veriler = [a for a in self.arac_listesi if a.get("durum") == "kirada"]
            self.lbl_sonuc.setText(f"Kiradaki Araç Sayısı: {len(veriler)}")
        elif secim == "Müsait Olanlar":
            veriler = [a for a in self.arac_listesi if a.get("durum") == "müsait"]
            self.lbl_sonuc.setText(f"Müsait Araç Sayısı: {len(veriler)}")
        elif secim == "Gelir Analizi":
            veriler = [a for a in self.arac_listesi if a.get("durum") == "kirada"]
            toplam_gelir = sum(int(a.get("ucret", 0)) for a in veriler)
            self.lbl_sonuc.setText(f"Aktif Kiralamaların Günlük Toplam Geliri: {toplam_gelir} TL")

        grafik_verisi = {}

        for a in veriler:
            marka = a.get("marka", "Bilinmiyor").capitalize()

            if secim == "Gelir Analizi":
                ucret = int(a.get("ucret", 0))
                grafik_verisi[marka] = grafik_verisi.get(marka, 0) + ucret
            else:
                grafik_verisi[marka] = grafik_verisi.get(marka, 0) + 1

        if grafik_verisi:
            ax.bar(grafik_verisi.keys(), grafik_verisi.values(), color='#007bff')
            ax.set_title(f"{secim} Grafiği")
            if secim == "Gelir Analizi":
                ax.set_ylabel("Toplam Gelir (TL)")
            else:
                ax.set_ylabel("Araç Sayısı")
        else:
            ax.text(0.5, 0.5, "Veri Bulunamadı", ha='center')

        canvas.draw()
        self.grafik_layout.addWidget(canvas)
