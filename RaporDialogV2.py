import matplotlib
matplotlib.use('Qt5Agg')

from PyQt5.QtWidgets import QVBoxLayout, QLabel, QHBoxLayout, QComboBox, QWidget

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator

from Gorsel import para_bicimle, plaka_bicimle
from Sayfa import Sayfa
from Hesaplama import aylik_gelir, gelir_ozeti, tamamlananlar

MUREKKEP = "#17212B"
AMBER = "#F5B301"
PLAKA_MAVISI = "#1F4E9C"
CIZGI = "#DDE2E7"
SOLUK = "#5B6673"

RAPORLAR = [
    "Genel istatistikler",
    "Kirada olanlar",
    "Müsait olanlar",
    "Günlük gelir (şu an kirada)",
    "Aylık gelir",
    "Araç bazında gelir",
    "Müşteri sıralaması",
]


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor="white")
        self.axes = fig.add_subplot(111)
        super().__init__(fig)


class RaporSayfa(Sayfa):
    def __init__(self, arac_listesi, kiralamalar=None, parent=None):
        super().__init__("Rapor ve analiz", parent)
        self.arac_listesi = arac_listesi
        self.kiralamalar = kiralamalar or []

        ust_layout = QHBoxLayout()
        lbl = QLabel("Rapor türü")
        lbl.setObjectName("rapor_baslik_label")
        self.cmb = QComboBox()
        self.cmb.setObjectName("rapor_combo")
        self.cmb.addItems(RAPORLAR)
        self.cmb.currentIndexChanged.connect(self.verileri_goster)

        ust_layout.addWidget(lbl)
        ust_layout.addWidget(self.cmb)
        ust_layout.addStretch()
        self.govde.addLayout(ust_layout)

        self.lbl_sonuc = QLabel("")
        self.lbl_sonuc.setObjectName("rapor_ozet")
        self.lbl_sonuc.setWordWrap(True)
        self.govde.addWidget(self.lbl_sonuc)

        self.lbl_detay = QLabel("")
        self.lbl_detay.setObjectName("rapor_detay")
        self.lbl_detay.setWordWrap(True)
        self.govde.addWidget(self.lbl_detay)

        self.grafik_widget = QWidget()
        self.grafik_widget.setObjectName("grafik_alani")
        self.grafik_layout = QVBoxLayout(self.grafik_widget)
        self.grafik_layout.setContentsMargins(12, 12, 12, 12)
        self.govde.addWidget(self.grafik_widget, 1)

        self.verileri_goster()

    def grafikleri_temizle(self):
        while self.grafik_layout.count():
            item = self.grafik_layout.takeAt(0)
            if item.widget():
                eski = item.widget()
                eski.setParent(None)   # hemen ağaçtan çıkar, ekranda artık bırakmasın
                eski.deleteLater()

    # ---------------------------------------------------------------- veri hazırlama
    def _filo_verisi(self, secim):
        """Eski, filo durumuna dayalı raporlar. (başlık, değerler, gelir_mi, özet)"""
        gelir_mi = secim == 3
        if secim == 0:
            veriler, ozet, baslik = self.arac_listesi, f"Filoda toplam {len(self.arac_listesi)} araç var.", \
                "Markaya göre araç sayısı"
        elif secim == 1:
            veriler = [a for a in self.arac_listesi if a.get("durum") == "kirada"]
            ozet, baslik = f"Şu anda {len(veriler)} araç kirada.", "Kiradaki araçlar (marka)"
        elif secim == 2:
            veriler = [a for a in self.arac_listesi if a.get("durum") == "müsait"]
            ozet, baslik = f"{len(veriler)} araç müsait.", "Müsait araçlar (marka)"
        else:
            veriler = [a for a in self.arac_listesi if a.get("durum") == "kirada"]
            ozet = f"Şu an kirada olan araçların günlük getirisi: {para_bicimle(sum(int(a.get('ucret', 0)) for a in veriler))}"
            baslik = "Markaya göre günlük getiri"

        grafik = {}
        for a in veriler:
            marka = (a.get("marka") or "Bilinmiyor").strip()
            # "bmw" ve "BMW" aynı marka sayılsın, ilk yazılış gösterilsin
            marka = next((m for m in grafik if m.casefold() == marka.casefold()), marka)
            grafik[marka] = grafik.get(marka, 0) + (int(a.get("ucret", 0)) if gelir_mi else 1)
        return baslik, list(grafik.keys()), list(grafik.values()), gelir_mi, ozet, ""

    def _gelir_verisi(self, secim):
        """Gerçekleşen gelir raporları (kiralama geçmişinden). Sadece tamamlanan kiralamalar sayılır."""
        tamam = tamamlananlar(self.kiralamalar)
        o = gelir_ozeti(self.kiralamalar)
        kalemler = (f"Planlanan {para_bicimle(o['planlanan'])}  |  geç iade ücreti + {para_bicimle(o['gec_ucret'])}  |  "
                    f"ek ücret + {para_bicimle(o['ek_ucret'])}  |  müşteriye iade - {para_bicimle(o['iade_tutari'])}")

        if secim == 4:
            aylar = aylik_gelir(self.kiralamalar)
            toplam = sum(g for _, g, _ in aylar)
            adet = sum(n for _, _, n in aylar)
            ozet = f"Son {len(aylar)} ayda {para_bicimle(toplam)} gelir, {adet} kiralama."
            return "Aylık net gelir", [a for a, _, _ in aylar], [g for _, g, _ in aylar], True, ozet, kalemler

        grup = {}
        for k in tamam:
            if secim == 5:
                anahtar = f'{plaka_bicimle(k["plaka"])}  {k["marka"]} {k["model"]}'
            else:
                anahtar = k.get("kiralayan", "Bilinmiyor")
            g = grup.setdefault(anahtar, [0, 0])
            g[0] += k.get("net_gelir") or 0
            g[1] += 1
        ilk = sorted(grup.items(), key=lambda x: x[1][0], reverse=True)[:8]
        if secim == 5:
            en = ilk[0] if ilk else None
            ozet = f"En çok gelir getiren araç: {en[0]} ({para_bicimle(en[1][0])})." if en else "Henüz tamamlanmış kiralama yok."
            baslik = "Araç bazında net gelir (ilk 8)"
            etiketler = [f"{a}" for a, _ in ilk]
        else:
            en = ilk[0] if ilk else None
            ozet = (f"En değerli müşteri: {en[0]} ({en[1][1]} kiralama, {para_bicimle(en[1][0])})."
                    if en else "Henüz tamamlanmış kiralama yok.")
            baslik = "Müşteri bazında net gelir (ilk 8)"
            etiketler = [f"{a} ({g[1]})" for a, g in ilk]
        return baslik, etiketler, [g[0] for _, g in ilk], True, ozet, kalemler

    # ---------------------------------------------------------------- çizim
    def verileri_goster(self):
        self.grafikleri_temizle()
        secim = self.cmb.currentIndex()
        baslik, etiketler, degerler, para_mi, ozet, detay = (
            self._filo_verisi(secim) if secim <= 3 else self._gelir_verisi(secim))
        self.lbl_sonuc.setText(ozet)
        self.lbl_detay.setText(detay)
        self.lbl_detay.setVisible(bool(detay))

        yatay = secim in (5, 6)
        canvas = MplCanvas(self)
        ax = canvas.axes

        for kenar in ("top", "right", "left" if not yatay else "bottom"):
            ax.spines[kenar].set_visible(False)
        ax.spines["bottom" if not yatay else "left"].set_color(CIZGI)

        if etiketler and any(degerler):
            renk = AMBER if para_mi else PLAKA_MAVISI
            para_bicim = FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
            if yatay:
                etiketler, degerler = etiketler[::-1], degerler[::-1]
                cubuklar = ax.barh(etiketler, degerler, color=renk, height=0.55)
                ax.bar_label(cubuklar, labels=[para_bicimle(d) for d in degerler], padding=5,
                             color=MUREKKEP, fontsize=9, fontweight="bold")
                ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
                ax.xaxis.set_major_formatter(para_bicim)
                ax.xaxis.grid(True, color=CIZGI, linewidth=0.8)
                ax.margins(x=0.22)
            else:
                cubuklar = ax.bar(etiketler, degerler, color=renk, width=0.5)
                ax.bar_label(cubuklar, labels=[para_bicimle(d) if para_mi else str(d) for d in degerler],
                             padding=4, color=MUREKKEP, fontsize=10, fontweight="bold")
                if para_mi:
                    ax.yaxis.set_major_formatter(para_bicim)
                ax.yaxis.set_major_locator(MaxNLocator(integer=True))
                ax.yaxis.grid(True, color=CIZGI, linewidth=0.8)
                ax.margins(y=0.15)
                ax.set_ylabel("Tutar (₺)" if para_mi else "Araç sayısı", color=SOLUK)
                if len(etiketler) > 6:   # etiketler üst üste binmesin
                    for etiket in ax.get_xticklabels():
                        etiket.set_rotation(30)
                        etiket.set_ha("right")
                        etiket.set_rotation_mode("anchor")
            ax.set_title(baslik, loc="left", color=MUREKKEP, fontsize=12, fontweight="bold", pad=14)
            ax.set_axisbelow(True)
            ax.tick_params(axis="both", length=0, colors=SOLUK, labelsize=9 if yatay else 10)
            if not yatay and (len(etiketler) > 9 or sum(len(e) for e in etiketler) > 80):
                ax.tick_params(axis="x", labelrotation=35)   # çok etiket varsa yatık yaz, çakışmasın
                for yazi in ax.get_xticklabels():
                    yazi.set_ha("right")
        else:
            ax.set_axis_off()
            ax.text(0.5, 0.5, "Bu rapor için gösterilecek veri yok", ha="center", va="center",
                    color=SOLUK, fontsize=12)

        canvas.figure.tight_layout()
        canvas.draw()
        self.grafik_layout.addWidget(canvas)