import re
import sys
import traceback
from datetime import datetime

from PyQt5.QtCore import Qt, QRectF, QSize, QStringListModel, QTimer
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QIntValidator, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import (QApplication, QStackedWidget, QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QMainWindow, QPushButton, QSizePolicy, QSpacerItem, QStyle,
                             QStyledItemDelegate, QTableWidget, QCompleter, QListView, QTableWidgetItem, QVBoxLayout, QWidget,
                             QAbstractItemView)

from VeriYoneticisi import (veri_yukle, veri_kaydet, katalog_yukle, katalog_kaydet, katalog_ekle,
                            kiralama_yukle, kiralama_kaydet)
from KiralamaDialog import KiralamaDialog
from KaportaDialog import KaportaSayfa, kaporta_ozet
from IadeDialog import IadeDialog
from GecmisDialog import GecmisSayfa
from Hesaplama import donem_filtrele, gelir_ozeti, tarih
from RaporDialogV2 import RaporSayfa
from stil import stil_uygula
import Bildirim as B

from Gorsel import (MUREKKEP, AMBER, PLAKA_MAVISI, SECIM, CIZGI, plaka_bicimle, tarih_bicimle, para_bicimle,
                    plaka_ciz, satir_zemini_ciz, PlakaRozeti, PlakaDelegate, DurumDelegate, KaportaDelegate)


class DolulukCubugu(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.oran = 0.0
        self.setFixedHeight(8)

    def oran_ayarla(self, oran):
        self.oran = max(0.0, min(1.0, oran))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        r = QRectF(self.rect())
        p.setBrush(QColor(CIZGI))
        p.drawRoundedRect(r, 4, 4)
        if self.oran > 0:
            p.setBrush(QColor(AMBER))
            p.drawRoundedRect(QRectF(0, 0, max(8.0, r.width() * self.oran), r.height()), 4, 4)


class OneriSatiriDelegate(QStyledItemDelegate):
    """Öneri listesinde satırları rahat okunur yükseklikte tutar."""

    def sizeHint(self, option, index):
        boyut = super().sizeHint(option, index)
        return QSize(boyut.width(), 34)


class OneriKutusu(QLineEdit):
    """Yazdıkça öneri açan kutu. Boşken tıklanınca/odaklanınca tüm öneriler görünür."""

    def __init__(self, placeholder, parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self._liste = QStringListModel(self)
        tamamlayici = QCompleter(self._liste, self)
        tamamlayici.setCaseSensitivity(Qt.CaseInsensitive)
        tamamlayici.setFilterMode(Qt.MatchStartsWith)
        tamamlayici.setCompletionMode(QCompleter.PopupCompletion)
        tamamlayici.setMaxVisibleItems(8)
        liste_gorunumu = QListView()
        tamamlayici.setPopup(liste_gorunumu)
        # setPopup kendi satır çizicisini atar; bizimkini en son takıyoruz
        liste_gorunumu.setItemDelegate(OneriSatiriDelegate(liste_gorunumu))
        self.setCompleter(tamamlayici)

    def oneriler_ayarla(self, oneriler):
        self._liste.setStringList(sorted(oneriler, key=str.casefold))

    def _hepsini_goster(self):
        if not self.text() and self._liste.rowCount() and self.hasFocus():
            self.completer().setCompletionPrefix("")
            self.completer().complete()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        QTimer.singleShot(0, self._hepsini_goster)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self._hepsini_goster()


class AracKiralamaUygulama(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Filo | Araç Kiralama Yönetimi")
        self.resize(1360, 780)
        self.setMinimumSize(1100, 640)

        self.arac_listesi = veri_yukle()
        self.katalog = katalog_yukle(self.arac_listesi)
        self.kiralamalar = kiralama_yukle()
        self._kiralamalari_esitle()

        # Ana ekran 0. sayfa; rapor, geçmiş ve kaporta ekranları üstüne tam sayfa olarak açılır
        self.yigin = QStackedWidget(self)
        self.setCentralWidget(self.yigin)
        self.merkez_widget = QWidget()
        self.yigin.addWidget(self.merkez_widget)
        self._sayfa = None
        self._onceki_plaka = None
        self.ana_layout = QHBoxLayout(self.merkez_widget)
        self.ana_layout.setContentsMargins(0, 0, 0, 0)
        self.ana_layout.setSpacing(0)

        self.ana_layout.addWidget(self._yan_menu_olustur())
        self.ana_layout.addWidget(self._icerik_olustur(), 1)

        self.tabloyu_hazirla()
        self.verileri_tabloya_yuke()
        self._oneri_listelerini_guncelle()

        self.toast = QLabel(self.merkez_widget)
        self.toast.setObjectName("toast")
        self.toast.hide()
        self._toast_zamanlayici = QTimer(self)
        self._toast_zamanlayici.setSingleShot(True)
        self._toast_zamanlayici.timeout.connect(self.toast.hide)

    # ------------------------------------------------------------------ arayüz kurulumu
    def _yan_menu_olustur(self):
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("sidebar")
        self.sidebar_frame.setFixedWidth(224)
        yan = QVBoxLayout(self.sidebar_frame)
        yan.setContentsMargins(0, 28, 0, 24)
        yan.setSpacing(2)

        rozet_satir = QHBoxLayout()
        rozet_satir.setContentsMargins(22, 0, 22, 0)
        rozet = PlakaRozeti("34 FİLO 01")
        rozet_satir.addWidget(rozet)
        rozet_satir.addStretch()
        yan.addLayout(rozet_satir)

        alt_baslik = QLabel("Araç kiralama yönetimi")
        alt_baslik.setObjectName("marka_alt")
        yan.addWidget(alt_baslik)
        yan.addSpacing(30)

        self.kirala_buton = self._yan_buton("Kiralama başlat", self.kiralama_baslat)
        self.iade_buton = self._yan_buton("Aracı iade et", self.arac_iade_et)
        self.kaporta_buton = self._yan_buton("Kaporta durumu", self.kaporta_ac)
        self.gecmis_buton = self._yan_buton("Kiralama geçmişi", self.gecmis_ac)
        self.btn_rapor = self._yan_buton("Rapor ve analiz", self.rapor_penceresi_ac)
        for b in (self.kirala_buton, self.iade_buton, self.kaporta_buton, self.gecmis_buton, self.btn_rapor):
            yan.addWidget(b)

        yan.addStretch(1)

        self.sil_buton = self._yan_buton("Aracı sil", self.arac_sil, tehlike=True)
        yan.addWidget(self.sil_buton)
        return self.sidebar_frame

    def _yan_buton(self, metin, slot, tehlike=False):
        b = QPushButton(metin)
        b.setObjectName("yan_buton_tehlike" if tehlike else "yan_buton")
        b.setCursor(Qt.PointingHandCursor)
        b.setMinimumHeight(46)
        b.clicked.connect(slot)
        return b

    def _istatistik(self, aciklama):
        kutu = QVBoxLayout()
        kutu.setSpacing(0)
        deger = QLabel("0")
        deger.setObjectName("istatistik_deger")
        deger.setAlignment(Qt.AlignRight)
        ack = QLabel(aciklama)
        ack.setObjectName("istatistik_aciklama")
        ack.setAlignment(Qt.AlignRight)
        kutu.addWidget(deger)
        kutu.addWidget(ack)
        return kutu, deger

    def _icerik_olustur(self):
        icerik = QWidget()
        icerik.setObjectName("icerik")
        sag = QVBoxLayout(icerik)
        sag.setContentsMargins(32, 28, 32, 24)
        sag.setSpacing(16)

        # Başlık + istatistikler
        ust = QHBoxLayout()
        baslik = QLabel("Araçlar")
        baslik.setObjectName("sayfa_baslik")
        ust.addWidget(baslik, 0, Qt.AlignBottom)
        ust.addStretch(1)
        k1, self.lbl_musait = self._istatistik("Müsait")
        k2, self.lbl_kirada = self._istatistik("Kirada")
        k3, self.lbl_gelir = self._istatistik("Günlük gelir")
        k4, self.lbl_bu_ay = self._istatistik("Bu ay gelir")
        for k in (k1, k2, k3, k4):
            ust.addLayout(k)
            ust.addSpacing(28)
        ust.takeAt(ust.count() - 1)
        sag.addLayout(ust)

        # Doluluk çubuğu
        doluluk = QHBoxLayout()
        self.doluluk_cubugu = DolulukCubugu()
        self.lbl_doluluk = QLabel("Filo doluluğu %0")
        self.lbl_doluluk.setObjectName("doluluk_etiket")
        doluluk.addWidget(self.doluluk_cubugu, 1)
        doluluk.addSpacing(12)
        doluluk.addWidget(self.lbl_doluluk)
        sag.addLayout(doluluk)
        sag.addSpacing(4)

        # Yeni araç formu
        self.form_cubugu = QFrame()
        self.form_cubugu.setObjectName("form_cubugu")
        form_dis = QVBoxLayout(self.form_cubugu)
        form_dis.setContentsMargins(18, 14, 14, 14)
        form_dis.setSpacing(8)
        form = QHBoxLayout()
        form.setSpacing(10)
        form_dis.addLayout(form)

        lbl = QLabel("Yeni araç")
        lbl.setObjectName("form_baslik")
        form.addWidget(lbl)
        form.addSpacing(6)

        self.plaka_text = QLineEdit()
        self.plaka_text.setPlaceholderText("Plaka (34 ABC 123)")
        self.marka_text = OneriKutusu("Marka")
        self.model_text = OneriKutusu("Model")
        self.ucret_text = QLineEdit()
        self.ucret_text.setPlaceholderText("Günlük ücret (₺)")
        self.ucret_text.setValidator(QIntValidator(0, 99999, self))
        for w in (self.plaka_text, self.marka_text, self.model_text, self.ucret_text):
            form.addWidget(w, 1)
            w.textChanged.connect(self._form_hatasini_temizle)

        # Enter bir sonraki kutuya geçer, son kutuda aracı ekler
        self.plaka_text.returnPressed.connect(self.marka_text.setFocus)
        self.marka_text.returnPressed.connect(self.model_text.setFocus)
        self.model_text.returnPressed.connect(self.ucret_text.setFocus)
        self.ucret_text.returnPressed.connect(self.arac_ekle)

        # Listeden seçim yapınca otomatik sıradaki kutuya geç
        self.marka_text.completer().activated[str].connect(lambda _: QTimer.singleShot(0, self.model_text.setFocus))
        self.model_text.completer().activated[str].connect(lambda _: QTimer.singleShot(0, self.ucret_text.setFocus))
        self.marka_text.textChanged.connect(self._model_onerilerini_guncelle)

        self.buton_ekle = QPushButton("Araç ekle")
        self.buton_ekle.setObjectName("buton_ekle")
        self.buton_ekle.setCursor(Qt.PointingHandCursor)
        self.buton_ekle.clicked.connect(self.arac_ekle)
        form.addWidget(self.buton_ekle)

        # hata mesajı pencere açmadan burada görünür
        self.lbl_form_mesaj = QLabel("")
        self.lbl_form_mesaj.setObjectName("form_mesaj")
        self.lbl_form_mesaj.hide()
        form_dis.addWidget(self.lbl_form_mesaj)
        sag.addWidget(self.form_cubugu)

        # Arama
        self.txt_arama = QLineEdit()
        self.txt_arama.setObjectName("arama")
        self.txt_arama.setPlaceholderText("Plaka, marka, model veya durum ara")
        self.txt_arama.setClearButtonEnabled(True)
        self.txt_arama.textChanged.connect(self.filtrele_araclar)
        sag.addWidget(self.txt_arama)

        # Tablo + boş durum
        self.arac_tablosu = QTableWidget()
        sag.addWidget(self.arac_tablosu, 1)

        self.lbl_bos = QLabel("")
        self.lbl_bos.setObjectName("bos_durum")
        self.lbl_bos.setAlignment(Qt.AlignCenter)
        self.lbl_bos.hide()
        sag.addWidget(self.lbl_bos, 1)
        return icerik

    # ------------------------------------------------------------------ marka / model önerileri
    def _oneri_listelerini_guncelle(self):
        self.marka_text.oneriler_ayarla(list(self.katalog))
        self._model_onerilerini_guncelle()

    def _model_onerilerini_guncelle(self):
        """Yazılan markaya ait modelleri önerir; marka boşsa tüm modeller gelir."""
        marka = self.marka_text.text().strip().casefold()
        if not marka:
            modeller = {m for liste in self.katalog.values() for m in liste}
        else:
            modeller = next((l for ad, l in self.katalog.items() if ad.casefold() == marka), [])
        self.model_text.oneriler_ayarla(list(modeller))

    # ------------------------------------------------------------------ tablo
    def tabloyu_hazirla(self):
        basliklar = ["Plaka", "Marka", "Model", "Günlük ücret", "Durum", "Kaporta", "Kiracı", "İade tarihi"]
        t = self.arac_tablosu
        t.setColumnCount(len(basliklar))
        t.setHorizontalHeaderLabels(basliklar)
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
        t.setItemDelegateForColumn(4, DurumDelegate(t))
        t.setItemDelegateForColumn(5, KaportaDelegate(t))
        t.cellDoubleClicked.connect(lambda *_: self.kaporta_ac())

        baslik = t.horizontalHeader()
        baslik.setHighlightSections(False)
        baslik.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        baslik.setStretchLastSection(False)
        # Plaka, durum ve kaporta sabit; marka/model/ücret/tarih içeriğe göre; kalan boşluğu kiracı alır
        for sutun, mod in ((0, QHeaderView.Fixed), (1, QHeaderView.ResizeToContents),
                           (2, QHeaderView.ResizeToContents), (3, QHeaderView.ResizeToContents),
                           (4, QHeaderView.Fixed), (5, QHeaderView.Fixed),
                           (6, QHeaderView.Stretch), (7, QHeaderView.ResizeToContents)):
            baslik.setSectionResizeMode(sutun, mod)
        baslik.setMinimumSectionSize(90)
        t.setColumnWidth(0, 170)
        t.setColumnWidth(4, 116)
        t.setColumnWidth(5, 150)

    def verileri_tabloya_yuke(self, liste_to_use=None):
        if liste_to_use is None:
            liste_to_use = self.arac_listesi

        self.arac_tablosu.setRowCount(len(liste_to_use))
        for satir, arac in enumerate(liste_to_use):
            kirada = arac.get("durum") == "kirada"
            veriler = [
                arac.get("plaka", ""),
                arac.get("marka", ""),
                arac.get("model", ""),
                para_bicimle(arac.get("ucret", 0)),
                arac.get("durum", "Bilinmiyor"),
                self._kaporta_anahtari(arac),
                (arac.get("kiralayan") or "") if kirada else "",
                tarih_bicimle(arac.get("bitis_tarihi")) if kirada else "",
            ]
            for sutun, veri in enumerate(veriler):
                self.arac_tablosu.setItem(satir, sutun, QTableWidgetItem(str(veri)))

        self._bos_durumu_guncelle(len(liste_to_use))
        self._istatistikleri_guncelle()

    @staticmethod
    def _kaporta_anahtari(arac):
        adet, degisen = kaporta_ozet(arac.get("kaporta"))
        if not adet:
            return "temiz"
        return f"{'degisen' if degisen else 'hasar'}:{adet}"

    def _satiri_sec(self, plaka):
        for satir in range(self.arac_tablosu.rowCount()):
            item = self.arac_tablosu.item(satir, 0)
            if item is not None and item.text() == plaka:
                self.arac_tablosu.selectRow(satir)
                return

    def kaporta_ac(self):
        arac_index, _ = self.secili_arac()
        if arac_index is None:
            return
        arac = self.arac_listesi[arac_index]
        plaka = arac["plaka"]
        arac_bilgi = f'{plaka_bicimle(plaka)}  {arac["marka"]} {arac["model"]}'

        sayfa = KaportaSayfa(arac.get("kaporta", {}), arac_bilgi)
        sayfa.kaydedildi.connect(lambda veri: self._kaporta_kaydet(arac, plaka, veri))
        self._sayfa_ac(sayfa, plaka)

    def _kaporta_kaydet(self, arac, plaka, veri):
        arac["kaporta"] = veri
        self._kaydet()
        self._sayfaya_don()
        adet, _ = kaporta_ozet(veri)
        self.toast_goster(f"{plaka_bicimle(plaka)} kaporta durumu kaydedildi ({adet} parça hasarlı)."
                          if adet else f"{plaka_bicimle(plaka)} kaporta durumu kaydedildi (hasarsız).")

    # ------------------------------------------------------------------ sayfa gezinmesi
    def _sayfa_ac(self, sayfa, plaka=None):
        """Sayfayı tüm pencereyi kaplayacak şekilde açar; Geri / Esc ile ana ekrana dönülür."""
        if self._sayfa is not None:
            return
        self._onceki_plaka = plaka
        self._sayfa = sayfa
        sayfa.geri.connect(self._sayfaya_don)
        self.toast.hide()
        self.yigin.addWidget(sayfa)
        self.yigin.setCurrentWidget(sayfa)

    def _sayfaya_don(self):
        sayfa, self._sayfa = self._sayfa, None
        if sayfa is None:
            return
        self.yigin.setCurrentWidget(self.merkez_widget)
        self.yigin.removeWidget(sayfa)
        sayfa.deleteLater()
        self.filtrele_araclar()          # sayfada veri değişmiş olabilir
        if self._onceki_plaka:
            self._satiri_sec(self._onceki_plaka)
            self._onceki_plaka = None

    def _bos_durumu_guncelle(self, gorunen):
        if gorunen:
            self.lbl_bos.hide()
            self.arac_tablosu.show()
            return
        if self.arac_listesi:
            self.lbl_bos.setText("Aramayla eşleşen araç yok.\nArama kutusunu temizleyin veya başka bir ifade deneyin.")
        else:
            self.lbl_bos.setText("Filoda henüz araç yok.\nYukarıdaki formdan ilk aracı ekleyin.")
        self.arac_tablosu.hide()
        self.lbl_bos.show()

    def _istatistikleri_guncelle(self):
        toplam = len(self.arac_listesi)
        kirada = [a for a in self.arac_listesi if a.get("durum") == "kirada"]
        musait = [a for a in self.arac_listesi if a.get("durum") == "müsait"]
        gelir = sum(int(a.get("ucret", 0) or 0) for a in kirada)
        self.lbl_musait.setText(str(len(musait)))
        self.lbl_kirada.setText(str(len(kirada)))
        self.lbl_gelir.setText(para_bicimle(gelir))
        bu_ay = gelir_ozeti(donem_filtrele(self.kiralamalar, "bu_ay"))
        self.lbl_bu_ay.setText(para_bicimle(bu_ay["net_gelir"]))
        oran = len(kirada) / toplam if toplam else 0
        self.doluluk_cubugu.oran_ayarla(oran)
        self.lbl_doluluk.setText(f"Filo doluluğu %{round(oran * 100)}")

    # ------------------------------------------------------------------ iş mantığı
    # ------------------------------------------------------------------ geri bildirim
    def toast_goster(self, metin, tur="basari"):
        """Kapatılması gerekmeyen kısa bildirim (tur: basari | uyari | hata)."""
        self.toast.setText(metin)
        self.toast.setProperty("tur", tur)
        B.yenile_stil(self.toast)
        self.toast.setMaximumWidth(max(300, self.merkez_widget.width() - self.sidebar_frame.width() - 80))
        self.toast.adjustSize()
        self._toast_konumla()
        self.toast.show()
        self.toast.raise_()
        self._toast_zamanlayici.start(3800)

    def _toast_konumla(self):
        sol = self.sidebar_frame.width()
        genislik = self.merkez_widget.width() - sol
        x = sol + (genislik - self.toast.width()) // 2
        y = self.merkez_widget.height() - self.toast.height() - 28
        self.toast.move(max(sol, x), y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "toast") and self.toast.isVisible():
            self._toast_konumla()

    def _form_hatasi(self, mesaj, alanlar):
        for a in alanlar:
            a.setProperty("hata", True)
            B.yenile_stil(a)
        self.lbl_form_mesaj.setText(mesaj)
        self.lbl_form_mesaj.setProperty("tur", "hata")
        B.yenile_stil(self.lbl_form_mesaj)
        self.lbl_form_mesaj.show()
        alanlar[0].setFocus()

    def _form_hatasini_temizle(self, *_):
        for a in (self.plaka_text, self.marka_text, self.model_text, self.ucret_text):
            if a.property("hata"):
                a.setProperty("hata", False)
                B.yenile_stil(a)
        self.lbl_form_mesaj.hide()

    # ------------------------------------------------------------------ iş mantığı
    def _kaydet(self):
        """Her işlemden sonra çağrılır: uygulama beklenmedik kapansa bile para hareketleri kaybolmaz."""
        veri_kaydet(self.arac_listesi)
        kiralama_kaydet(self.kiralamalar)

    def _kiralamalari_esitle(self):
        """Kirada görünen ama kiralama kaydı olmayan araçlar için (eski veriler) kayıt oluşturur."""
        degisti = False
        for arac in self.arac_listesi:
            if arac.get("durum") != "kirada" or self._kayit_bul(arac.get("kiralama_id")):
                continue
            try:
                gun = max(1, (tarih(arac["bitis_tarihi"]) - tarih(arac["baslangic_tarihi"])).days)
            except (KeyError, TypeError, ValueError):
                continue
            kayit = self._yeni_kayit(arac, arac.get("kiralayan"), arac.get("tc_no"),
                                     arac["baslangic_tarihi"], arac["bitis_tarihi"], gun * int(arac["ucret"]))
            arac["kiralama_id"] = kayit["id"]
            degisti = True
        if degisti:
            self._kaydet()

    def _kayit_bul(self, kayit_id):
        return next((k for k in self.kiralamalar if kayit_id is not None and k.get("id") == kayit_id), None)

    def _yeni_kayit(self, arac, kiralayan, tc, baslangic, bitis, tutar):
        sonraki_id = max((k.get("id", 0) for k in self.kiralamalar), default=0) + 1
        gun = max(1, (tarih(bitis) - tarih(baslangic)).days)
        kayit = {
            "id": sonraki_id, "plaka": arac["plaka"], "marka": arac["marka"], "model": arac["model"],
            "kiralayan": kiralayan, "tc_no": tc, "baslangic": baslangic, "bitis": bitis, "gun": gun,
            "gunluk_ucret": int(arac["ucret"]), "planlanan_tutar": int(tutar), "durum": "aktif",
        }
        self.kiralamalar.append(kayit)
        return kayit

    def closeEvent(self, event):
        self._kaydet()
        event.accept()

    def plaka_kontrol(self, plaka):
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
                if len(harf_kodu) > 3:
                    break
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
            kutular = (("plaka", self.plaka_text), ("marka", self.marka_text),
                       ("model", self.model_text), ("günlük ücret", self.ucret_text))

            bos = [(ad, k) for ad, k in kutular if not k.text().strip()]
            if bos:
                self._form_hatasi("Şu alanlar boş: " + ", ".join(ad for ad, _ in bos) + ".", [k for _, k in bos])
                return

            plaka = self.plaka_text.text().strip()
            marka = self.marka_text.text().strip()
            model = self.model_text.text().strip()

            gecerli, mesaj = self.plaka_kontrol(plaka)
            if not gecerli:
                self._form_hatasi(f"{mesaj.rstrip('!. ')} (örnek: 34 ABC 123)", [self.plaka_text])
                return

            # "34 abc 123" ile "34ABC123" aynı araç sayılsın
            plaka = plaka.upper().replace(" ", "")
            if any(arac['plaka'] == plaka for arac in self.arac_listesi):
                self._form_hatasi(f"{plaka_bicimle(plaka)} plakalı araç zaten kayıtlı.", [self.plaka_text])
                return

            try:
                int_ucret = int(self.ucret_text.text().strip())
            except ValueError:
                int_ucret = 0
            if int_ucret <= 0:
                self._form_hatasi("Günlük ücret sıfırdan büyük olmalı.", [self.ucret_text])
                return

            # Büyük/küçük harf düzeltilir, yeni marka/model kataloğa eklenir
            def duzelt(metin):
                return metin[0].upper() + metin[1:] if metin == metin.lower() else metin

            marka, model, yeni_marka, yeni_model = katalog_ekle(self.katalog, duzelt(marka), duzelt(model))
            if yeni_marka or yeni_model:
                katalog_kaydet(self.katalog)
                self._oneri_listelerini_guncelle()

            self.arac_listesi.append({
                'plaka': plaka,
                'marka': marka,
                'model': model,
                'ucret': int_ucret,
                'durum': "müsait",
                'kiralayan': None,
                'baslangic_tarihi': None,
                'bitis_tarihi': None
            })
            self._kaydet()
            self.filtrele_araclar()

            for alan in (self.plaka_text, self.marka_text, self.model_text, self.ucret_text):
                alan.clear()
            self.plaka_text.setFocus()

            metin = f"{plaka_bicimle(plaka)} filoya eklendi."
            if yeni_marka or yeni_model:
                metin += f" '{marka} {model}' kataloğa kaydedildi."
            self.toast_goster(metin)

        except Exception as e:
            B.hata(self, "Beklenmeyen hata", f"Araç eklenirken bir sorun oluştu:\n{e}")
            traceback.print_exc()

    def kiralama_baslat(self):
        arac_index, tablo_satir = self.secili_arac()
        if arac_index is None:
            return
        secili_arac = self.arac_listesi[arac_index]
        arac_bilgi = f'{plaka_bicimle(secili_arac["plaka"])}  {secili_arac["marka"]} {secili_arac["model"]}'

        if secili_arac["durum"] != "müsait":
            B.uyari(self, "Araç şu anda kirada",
                    f"{arac_bilgi} kirada olduğu için yeni kiralama başlatılamaz. Önce aracı iade alın.")
            return

        dialog = KiralamaDialog(arac_ucreti=secili_arac["ucret"], arac_bilgi=arac_bilgi, parent=self)

        if dialog.exec_() == QDialog.Accepted:
            veri = dialog.get_data()
            secili_arac["durum"] = "kirada"
            secili_arac["kiralayan"] = veri["kiralayan"]
            secili_arac["tc_no"] = veri["tc"]
            secili_arac["baslangic_tarihi"] = veri["baslangic"]
            secili_arac["bitis_tarihi"] = veri["bitis"]
            kayit = self._yeni_kayit(secili_arac, veri["kiralayan"], veri["tc"], veri["baslangic"],
                                     veri["bitis"], veri["ucret"])
            secili_arac["kiralama_id"] = kayit["id"]
            self._kaydet()
            self.filtrele_araclar()

            B.bilgi(self, "Kiralama tamamlandı", "Araç müşteriye teslim edilebilir.", detaylar=[
                ("Araç", arac_bilgi),
                ("Müşteri", veri["kiralayan"]),
                ("TC kimlik no", veri["tc"]),
                ("Dönem", f'{tarih_bicimle(veri["baslangic"])} - {tarih_bicimle(veri["bitis"])} ({veri["gun"]} gün)'),
                ("Toplam tutar", para_bicimle(veri["ucret"])),
            ])

    def arac_iade_et(self):
        try:
            arac_index, tablo_satir = self.secili_arac()
            if arac_index is None:
                return
            secili_arac = self.arac_listesi[arac_index]
            plaka = plaka_bicimle(secili_arac["plaka"])

            if secili_arac["durum"] != "kirada":
                B.uyari(self, "Araç zaten müsait", f"{plaka} şu anda kirada değil, iade alınacak bir kayıt yok.")
                return

            kayit = self._kayit_bul(secili_arac.get("kiralama_id"))
            if kayit is None:
                B.hata(self, "Kiralama kaydı bulunamadı", "Bu araç için kiralama kaydı yok, iade hesaplanamıyor.")
                return

            arac_bilgi = f'{plaka}  {secili_arac["marka"]} {secili_arac["model"]}'
            dialog = IadeDialog(kayit, arac_bilgi, parent=self)
            if dialog.exec_() != QDialog.Accepted:
                return
            sonuc = dialog.get_data()
            h = sonuc["hesap"]

            # kiralama kaydını tamamla (gelir bu kayıttan hesaplanır)
            kayit.update({
                "durum": "tamamlandi", "iade_tarihi": sonuc["iade_tarihi"], "gercek_gun": h["gercek_gun"],
                "erken_gun": h["erken_gun"], "gec_gun": h["gec_gun"], "iade_tutari": h["iade_tutari"],
                "gec_ucret": h["gec_ucret"], "ek_ucret": h["ek_ucret"], "ek_not": sonuc["ek_not"],
                "net_gelir": h["net_gelir"],
            })

            secili_arac["durum"] = "müsait"
            secili_arac["kiralayan"] = None
            secili_arac["tc_no"] = None
            secili_arac["baslangic_tarihi"] = None
            secili_arac["bitis_tarihi"] = None
            secili_arac["kiralama_id"] = None
            self._kaydet()
            self.filtrele_araclar()

            fark = h["odeme_farki"]
            if fark > 0:
                self.toast_goster(f"{plaka} iade alındı. Müşteriden {para_bicimle(fark)} tahsil edildi.")
            elif fark < 0:
                self.toast_goster(f"{plaka} iade alındı. Müşteriye {para_bicimle(-fark)} iade edildi.")
            else:
                self.toast_goster(f"{plaka} iade alındı.")

        except Exception as e:
            B.hata(self, "İade yapılamadı", f"İade işlemi sırasında bir sorun oluştu:\n{e}")
            traceback.print_exc()

    def arac_sil(self):
        try:
            arac_index, tablo_satir = self.secili_arac()
            if arac_index is None:
                return
            secili_arac = self.arac_listesi[arac_index]
            plaka = plaka_bicimle(secili_arac["plaka"])
            ad = f"{plaka} {secili_arac['marka']} {secili_arac['model']}"

            if secili_arac["durum"] == "kirada":
                B.uyari(self, "Araç silinemez", f"{ad} şu anda kirada. Silmeden önce aracı iade alın.")
                return

            if not B.onay(self, "Araç silinsin mi?", f"{ad} filodan kalıcı olarak silinecek. "
                                                     f"Bu işlem geri alınamaz.",
                          onay_metni="Aracı sil", tehlike=True):
                return

            del self.arac_listesi[arac_index]
            self._kaydet()
            self.filtrele_araclar()
            self.toast_goster(f"{plaka} filodan silindi.")
        except Exception as e:
            B.hata(self, "Silinemedi", f"Silme işlemi sırasında bir sorun oluştu:\n{e}")
            traceback.print_exc()

    def secili_arac(self):
        secili_satirlar = self.arac_tablosu.selectionModel().selectedRows()

        if not secili_satirlar:
            self.toast_goster("Önce tablodan bir araç seçin.", "uyari")
            return None, None
        satir_index = secili_satirlar[0].row()
        plaka_item = self.arac_tablosu.item(satir_index, 0)

        if plaka_item is None:
            B.hata(self, "Araç bulunamadı", "Seçili satırda plaka bilgisi yok.")
            return None, None
        plaka = plaka_item.text()
        for arac_index, arac in enumerate(self.arac_listesi):
            if arac["plaka"] == plaka:
                return arac_index, satir_index
        return None, None

    def rapor_penceresi_ac(self):
        self._sayfa_ac(RaporSayfa(self.arac_listesi, self.kiralamalar), self._secili_plaka())

    def gecmis_ac(self):
        self._sayfa_ac(GecmisSayfa(self.kiralamalar), self._secili_plaka())

    def _secili_plaka(self):
        """Sayfadan dönünce aynı satır seçili kalsın diye."""
        satirlar = self.arac_tablosu.selectionModel().selectedRows()
        if not satirlar:
            return None
        item = self.arac_tablosu.item(satirlar[0].row(), 0)
        return item.text() if item else None

    def filtrele_araclar(self):
        arama_metni = self.txt_arama.text().strip().lower().replace(" ", "")

        def eslesir(arac):
            alanlar = (arac.get("plaka", ""), arac.get("marka", ""), arac.get("model", ""), arac.get("durum", ""))
            return any(arama_metni in a.lower().replace(" ", "") for a in alanlar)

        self.verileri_tabloya_yuke([a for a in self.arac_listesi if eslesir(a)])


if __name__ == '__main__':
    app = QApplication(sys.argv)

    stil_uygula(app)

    window = AracKiralamaUygulama()
    window.show()
    sys.exit(app.exec_())