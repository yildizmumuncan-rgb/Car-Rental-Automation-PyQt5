"""Kiralama geçmişi: tüm kiralamalar, dönem filtresi, arama ve gelir özeti."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QAbstractItemView, QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel,
                             QLineEdit, QTableWidget, QTableWidgetItem, QVBoxLayout)

import Bildirim as B
from Gorsel import IadeDurumDelegate, PlakaDelegate, para_bicimle, plaka_bicimle, tarih_bicimle
from Sayfa import Sayfa
from Hesaplama import donem_filtrele, gelir_ozeti, kayit_tarihi

DONEMLER = [("Tüm zamanlar", "tumu"), ("Bu ay", "bu_ay"), ("Son 30 gün", "son_30"), ("Son 90 gün", "son_90")]
BASLIKLAR = ["Plaka", "Araç", "Müşteri", "Başlangıç", "Bitiş / iade", "Durum", "Tutar"]


def durum_anahtari(k):
    if k.get("durum") == "aktif":
        return "aktif"
    if k.get("gec_gun"):
        return f'gec:{k["gec_gun"]}'
    if k.get("erken_gun"):
        return f'erken:{k["erken_gun"]}'
    return "zamaninda"


class GecmisSayfa(Sayfa):
    def __init__(self, kayitlar, parent=None):
        super().__init__("Kiralama geçmişi", parent)
        self.kayitlar = kayitlar
        self.gorunen = []

        ana = self.govde
        ust = QHBoxLayout()
        ust.addStretch(1)
        self.istatistikler = {}
        for anahtar, ad in (("adet", "Kiralama"), ("net", "Net gelir"), ("ek", "Geç ve ek ücretler"),
                            ("iade", "İade edilen")):
            kutu = QVBoxLayout()
            kutu.setSpacing(0)
            deger = QLabel("0")
            deger.setObjectName("istatistik_deger")
            deger.setAlignment(Qt.AlignRight)
            aciklama = QLabel(ad)
            aciklama.setObjectName("istatistik_aciklama")
            aciklama.setAlignment(Qt.AlignRight)
            kutu.addWidget(deger)
            kutu.addWidget(aciklama)
            ust.addLayout(kutu)
            ust.addSpacing(26)
            self.istatistikler[anahtar] = deger
        ust.takeAt(ust.count() - 1)
        ana.addLayout(ust)

        filtre = QHBoxLayout()
        filtre.setSpacing(10)
        self.cmb_donem = QComboBox()
        for ad, _ in DONEMLER:
            self.cmb_donem.addItem(ad)
        self.cmb_donem.setMinimumWidth(160)
        self.cmb_donem.currentIndexChanged.connect(self._doldur)
        filtre.addWidget(self.cmb_donem)
        self.txt_ara = QLineEdit()
        self.txt_ara.setObjectName("arama")
        self.txt_ara.setPlaceholderText("Plaka, müşteri, marka veya model ara")
        self.txt_ara.setClearButtonEnabled(True)
        self.txt_ara.textChanged.connect(self._doldur)
        filtre.addWidget(self.txt_ara, 1)
        ana.addLayout(filtre)

        self.tablo = QTableWidget()
        t = self.tablo
        t.setColumnCount(len(BASLIKLAR))
        t.setHorizontalHeaderLabels(BASLIKLAR)
        t.verticalHeader().setVisible(False)
        t.verticalHeader().setDefaultSectionSize(54)
        t.setShowGrid(False)
        t.setWordWrap(False)
        t.setFrameShape(QFrame.NoFrame)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setSelectionMode(QAbstractItemView.SingleSelection)
        t.setFocusPolicy(Qt.NoFocus)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        t.setItemDelegateForColumn(0, PlakaDelegate(t))
        t.setItemDelegateForColumn(5, IadeDurumDelegate(t))
        t.cellDoubleClicked.connect(self._detay_goster)
        baslik_gorunumu = t.horizontalHeader()
        baslik_gorunumu.setHighlightSections(False)
        baslik_gorunumu.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        baslik_gorunumu.setStretchLastSection(False)
        for sutun, mod in ((0, QHeaderView.Fixed), (1, QHeaderView.ResizeToContents), (2, QHeaderView.Stretch),
                           (3, QHeaderView.ResizeToContents), (4, QHeaderView.ResizeToContents),
                           (5, QHeaderView.Fixed), (6, QHeaderView.ResizeToContents)):
            baslik_gorunumu.setSectionResizeMode(sutun, mod)
        baslik_gorunumu.setMinimumSectionSize(90)
        t.setColumnWidth(0, 170)
        t.setColumnWidth(5, 140)
        ana.addWidget(t, 1)

        self.lbl_bos = QLabel("Bu filtreyle eşleşen kiralama yok.")
        self.lbl_bos.setObjectName("bos_durum")
        self.lbl_bos.setAlignment(Qt.AlignCenter)
        self.lbl_bos.hide()
        ana.addWidget(self.lbl_bos, 1)

        self.lbl_ipucu = QLabel("Ayrıntı için bir satıra çift tıklayın.")
        self.lbl_ipucu.setObjectName("doluluk_etiket")
        ana.addWidget(self.lbl_ipucu)

        self._doldur()

    def _doldur(self, *_):
        donem = DONEMLER[self.cmb_donem.currentIndex()][1]
        arama = self.txt_ara.text().strip().lower().replace(" ", "")
        liste = donem_filtrele(self.kayitlar, donem)

        def eslesir(k):
            alanlar = (k.get("plaka", ""), k.get("kiralayan", ""), k.get("marka", ""), k.get("model", ""))
            return any(arama in str(a).lower().replace(" ", "") for a in alanlar)

        self.gorunen = sorted((k for k in liste if eslesir(k)), key=lambda k: (kayit_tarihi(k), k["id"]), reverse=True)

        self.tablo.setRowCount(len(self.gorunen))
        for satir, k in enumerate(self.gorunen):
            aktif = k.get("durum") == "aktif"
            tutar = k["planlanan_tutar"] if aktif else k.get("net_gelir", 0)
            degerler = [
                k["plaka"], f'{k["marka"]} {k["model"]}', k.get("kiralayan", ""),
                tarih_bicimle(k["baslangic"]), tarih_bicimle(k["bitis"] if aktif else k.get("iade_tarihi")),
                durum_anahtari(k), para_bicimle(tutar) + (" (ödendi)" if aktif else ""),
            ]
            for sutun, deger in enumerate(degerler):
                self.tablo.setItem(satir, sutun, QTableWidgetItem(str(deger)))

        var = bool(self.gorunen)
        self.tablo.setVisible(var)
        self.lbl_bos.setVisible(not var)

        o = gelir_ozeti(self.gorunen)
        self.istatistikler["adet"].setText(str(len(self.gorunen)))
        self.istatistikler["net"].setText(para_bicimle(o["net_gelir"]))
        self.istatistikler["ek"].setText(para_bicimle(o["gec_ucret"] + o["ek_ucret"]))
        self.istatistikler["iade"].setText(para_bicimle(o["iade_tutari"]))
        if o["aktif_adet"]:
            self.lbl_ipucu.setText(f'Ayrıntı için bir satıra çift tıklayın. Net gelire sadece tamamlanan kiralamalar '
                                   f'dahildir, {o["aktif_adet"]} aktif kiralama ({para_bicimle(o["aktif_tutar"])}) hariç.')
        else:
            self.lbl_ipucu.setText("Ayrıntı için bir satıra çift tıklayın.")

    def _detay_goster(self, satir, _):
        k = self.gorunen[satir]
        satirlar = [
            ("Araç", f'{plaka_bicimle(k["plaka"])}  {k["marka"]} {k["model"]}'),
            ("Müşteri", f'{k.get("kiralayan", "-")}  (TC {k.get("tc_no", "-")})'),
            ("Planlanan dönem", f'{tarih_bicimle(k["baslangic"])} - {tarih_bicimle(k["bitis"])} ({k["gun"]} gün)'),
            ("Günlük ücret", para_bicimle(k["gunluk_ucret"])),
            ("Başlangıçta ödenen", para_bicimle(k["planlanan_tutar"])),
        ]
        if k.get("durum") == "aktif":
            B.detay(self, "Aktif kiralama", "Araç henüz iade edilmedi.", satirlar)
            return
        satirlar.append(("Teslim tarihi", f'{tarih_bicimle(k["iade_tarihi"])} ({k["gercek_gun"]} gün kullanıldı)'))
        if k.get("gec_gun"):
            satirlar.append(("Geç iade ücreti", f'+ {para_bicimle(k["gec_ucret"])} ({k["gec_gun"]} gün)'))
        if k.get("erken_gun"):
            satirlar.append(("Müşteriye iade", f'- {para_bicimle(k["iade_tutari"])} ({k["erken_gun"]} gün)'))
        if k.get("ek_ucret"):
            satirlar.append(("Ek ücret", f'+ {para_bicimle(k["ek_ucret"])}' + (f' ({k["ek_not"]})' if k.get("ek_not") else "")))
        satirlar.append(("Net gelir", para_bicimle(k["net_gelir"])))
        B.detay(self, "Kiralama özeti", "", satirlar)