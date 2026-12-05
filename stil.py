"""Uygulamanın tüm stili koda gömülüdür; ayrı bir .qss veya ikon dosyası gerekmez."""
import os
import tempfile

OK_ASAGI_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="8" viewBox="0 0 12 8"><path d="M1.5 1.5 6 6l4.5-4.5" fill="none" stroke="#5B6673" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

STIL = r'''/* ================================================
   FİLO | Araç Kiralama - Stil dosyası
   Palet:  asfalt #17212B  |  plaka sarısı #F5B301
           plaka mavisi #1F4E9C  |  zemin #F2F4F6
   ================================================ */

* {
    font-family: 'Segoe UI', 'Inter', 'Roboto', sans-serif;
    font-size: 13px;
    color: #17212B;
}

QMainWindow, QDialog {
    background-color: #F2F4F6;
}

QWidget#icerik {
    background-color: #F2F4F6;
}

/* ---------- Yan menü ---------- */
QFrame#sidebar {
    background-color: #17212B;
}

QLabel#marka_alt {
    color: #8A97A6;
    font-size: 12px;
    padding: 10px 24px 0 24px;
}

QPushButton#yan_buton {
    background-color: transparent;
    color: #E6EBF0;
    border: none;
    border-left: 4px solid transparent;
    text-align: left;
    padding: 0 20px;
    font-size: 14px;
}

QPushButton#yan_buton:hover {
    background-color: #1F2B37;
    border-left: 4px solid #F5B301;
    color: #FFFFFF;
}

QPushButton#yan_buton:pressed {
    background-color: #263544;
}

QPushButton#yan_buton_tehlike {
    background-color: transparent;
    color: #FF9C93;
    border: 1px solid #7A3A41;
    border-radius: 8px;
    margin: 0 20px;
    padding: 0;
    text-align: center;
    font-size: 14px;
    font-weight: 600;
}

QPushButton#yan_buton_tehlike:hover {
    background-color: #D64545;
    border: 1px solid #D64545;
    color: #FFFFFF;
}

QPushButton#yan_buton_tehlike:pressed {
    background-color: #B3342B;
    border: 1px solid #B3342B;
}

/* ---------- Sayfa başlığı ve istatistikler ---------- */
QLabel#sayfa_baslik {
    font-size: 30px;
    font-weight: 700;
    color: #17212B;
}

QLabel#istatistik_deger {
    font-size: 22px;
    font-weight: 700;
    color: #17212B;
}

QLabel#istatistik_aciklama {
    font-size: 12px;
    color: #5B6673;
}

QLabel#doluluk_etiket {
    font-size: 12px;
    color: #5B6673;
}

/* ---------- Yeni araç formu ---------- */
QFrame#form_cubugu {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E7;
    border-radius: 12px;
}

QLabel#form_baslik {
    font-size: 14px;
    font-weight: 700;
    background: transparent;
}

QPushButton#buton_ekle {
    background-color: #F5B301;
    color: #17212B;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: 700;
}

QPushButton#buton_ekle:hover {
    background-color: #FFC62E;
}

QPushButton#buton_ekle:pressed {
    background-color: #D99A00;
}

/* ---------- Giriş kutuları ---------- */
QLineEdit, QDateEdit, QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #CBD2D9;
    border-radius: 8px;
    padding: 9px 12px;
    color: #17212B;
    selection-background-color: #F5B301;
    selection-color: #17212B;
}

QLineEdit:hover, QDateEdit:hover, QComboBox:hover {
    border: 1px solid #8A97A6;
}

QLineEdit:focus, QDateEdit:focus, QComboBox:focus {
    border: 2px solid #1F4E9C;
    padding: 8px 11px;
}

QLineEdit#arama {
    padding: 11px 14px;
    font-size: 14px;
}

/* ---------- Tablo ---------- */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E7;
    border-radius: 12px;
    outline: none;
    font-size: 13px;
    selection-background-color: #FFF3D1;
    selection-color: #17212B;
}

QTableWidget::item {
    padding-left: 14px;
    border-bottom: 1px solid #EEF1F4;
}

QTableWidget::item:selected {
    background-color: #FFF3D1;
    color: #17212B;
}

QHeaderView {
    background-color: transparent;
}

QHeaderView::section {
    background-color: #FFFFFF;
    color: #5B6673;
    padding: 12px 14px;
    border: none;
    border-bottom: 2px solid #17212B;
    font-weight: 600;
    font-size: 12px;
    text-align: left;
}

QTableCornerButton::section {
    background-color: #FFFFFF;
    border: none;
}

QLabel#bos_durum {
    background-color: #FFFFFF;
    border: 1px dashed #CBD2D9;
    border-radius: 12px;
    color: #5B6673;
    font-size: 15px;
}

/* ---------- Kaydırma çubuğu ---------- */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}
QScrollBar::handle:vertical {
    background: #CBD2D9;
    min-height: 28px;
    border-radius: 3px;
}
QScrollBar::handle:vertical:hover {
    background: #8A97A6;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* ---------- Açılır kutu (ComboBox) ve tarih oku ---------- */
QComboBox::drop-down, QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border: none;
}

QComboBox::down-arrow, QDateEdit::down-arrow {
    image: url(assets/ok_asagi.svg);
    width: 12px;
    height: 8px;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #CBD2D9;
    selection-background-color: #FFF3D1;
    selection-color: #17212B;
    outline: none;
}

QComboBox QAbstractItemView::item {
    min-height: 32px;
    padding-left: 10px;
}

QCalendarWidget QWidget {
    background-color: #FFFFFF;
}

QCalendarWidget QAbstractItemView:enabled {
    selection-background-color: #F5B301;
    selection-color: #17212B;
}

/* ---------- Kiralama penceresi ---------- */
QDialog#kiralama_dialog {
    background-color: #FFFFFF;
}

QDialog#kiralama_dialog QLabel {
    background: transparent;
    color: #5B6673;
    font-size: 12px;
}

QDialog#kiralama_dialog QLabel#dialog_baslik {
    font-size: 24px;
    font-weight: 700;
    color: #17212B;
}

QDialog#kiralama_dialog QLabel#dialog_arac {
    font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
    font-size: 14px;
    font-weight: bold;
    color: #1F4E9C;
}

QWidget#ucret_kutusu {
    background-color: #17212B;
    border-radius: 12px;
}

QDialog#kiralama_dialog QLabel#ucret_baslik {
    color: #8A97A6;
    font-size: 12px;
    background: transparent;
}

QDialog#kiralama_dialog QLabel#fiyat_etiketi {
    color: #F5B301;
    font-size: 30px;
    font-weight: 700;
}

QDialog#kiralama_dialog QLabel#fiyat_etiketi[hata="true"] {
    color: #FF8A80;
    font-size: 16px;
    padding: 8px 0;
}

QPushButton#btn_tamam {
    background-color: #F5B301;
    color: #17212B;
    border: none;
    border-radius: 8px;
    padding: 11px 20px;
    font-weight: 700;
    min-width: 150px;
}
QPushButton#btn_tamam:hover   { background-color: #FFC62E; }
QPushButton#btn_tamam:pressed { background-color: #D99A00; }

QPushButton#btn_iptal {
    background-color: transparent;
    color: #5B6673;
    border: 1px solid #CBD2D9;
    border-radius: 8px;
    padding: 11px 20px;
    font-weight: 600;
    min-width: 80px;
}
QPushButton#btn_iptal:hover { background-color: #F2F4F6; color: #17212B; }

/* ---------- Rapor penceresi ---------- */
QDialog#rapor_dialog {
    background-color: #F2F4F6;
}

QLabel#rapor_baslik_label {
    font-size: 14px;
    font-weight: 600;
    margin-right: 8px;
}

QComboBox#rapor_combo {
    min-width: 200px;
}

QLabel#rapor_ozet {
    font-size: 22px;
    font-weight: 700;
    color: #17212B;
}

QWidget#grafik_alani {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E7;
    border-radius: 12px;
}

/* ---------- Öneri listesi (otomatik tamamlama) ---------- */
QListView {
    background-color: #FFFFFF;
    border: 1px solid #CBD2D9;
    border-radius: 8px;
    outline: none;
    font-size: 13px;
}

QListView::item {
    padding-left: 12px;
}

QListView::item:selected, QListView::item:hover {
    background-color: #FFF3D1;
    color: #17212B;
}

/* ---------- Hatalı alan (satır içi doğrulama) ---------- */
QLineEdit[hata="true"], QDateEdit[hata="true"] {
    border: 2px solid #D64545;
    background-color: #FFF8F7;
    padding: 8px 11px;
}

QLabel#form_mesaj {
    background: transparent;
    font-size: 12px;
    font-weight: 600;
    padding-left: 2px;
}

QLabel#form_mesaj[tur="hata"] {
    color: #B3342B;
}

QDialog#kiralama_dialog QLabel#dialog_hata {
    color: #B3342B;
    font-size: 12px;
    font-weight: 600;
    background-color: #FDE4E1;
    border-radius: 8px;
    padding: 9px 12px;
}

/* ---------- Bildirim şeridi ---------- */
QLabel#toast {
    background-color: #17212B;
    color: #FFFFFF;
    border-radius: 10px;
    padding: 12px 22px;
    font-size: 13px;
    font-weight: 600;
}

QLabel#toast[tur="uyari"] {
    background-color: #F5B301;
    color: #17212B;
}

QLabel#toast[tur="hata"] {
    background-color: #B3342B;
    color: #FFFFFF;
}

/* ---------- Bildirim / onay penceresi ---------- */
QDialog#bildirim {
    background-color: #FFFFFF;
}

QDialog#bildirim QLabel {
    background: transparent;
}

QLabel#bildirim_baslik {
    font-size: 18px;
    font-weight: 700;
    color: #17212B;
}

QLabel#bildirim_mesaj {
    font-size: 13px;
    color: #5B6673;
}

QFrame#bildirim_detay {
    background-color: #F2F4F6;
    border: none;
    border-radius: 10px;
}

QLabel#detay_etiket {
    font-size: 12px;
    color: #5B6673;
}

QLabel#detay_deger {
    font-size: 13px;
    font-weight: 600;
    color: #17212B;
}

QDialog#bildirim QPushButton#btn_tamam, QDialog#bildirim QPushButton#btn_tehlike {
    min-width: 110px;
}

QDialog#bildirim QPushButton#btn_iptal {
    min-width: 90px;
}

QPushButton#btn_tehlike {
    background-color: #D64545;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 11px 20px;
    font-weight: 700;
}
QPushButton#btn_tehlike:hover   { background-color: #E5574B; }
QPushButton#btn_tehlike:pressed { background-color: #B3342B; }

QPushButton:focus#btn_iptal, QPushButton:focus#btn_tamam, QPushButton:focus#btn_tehlike {
    outline: none;
}

/* ---------- Tam ekran sayfalar (Geri butonlu) ---------- */
QWidget#sayfa, QWidget#sayfa_govde {
    background-color: #F2F4F6;
}

QFrame#sayfa_ust {
    background-color: #FFFFFF;
    border: none;
    border-bottom: 1px solid #DDE2E7;
}

QPushButton#geri_buton {
    background-color: #F2F4F6;
    color: #17212B;
    border: 1px solid #DDE2E7;
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 14px;
    font-weight: 600;
}

QPushButton#geri_buton:hover {
    background-color: #FFF3D1;
    border: 1px solid #F5B301;
}

QPushButton#geri_buton:pressed {
    background-color: #FFE9B8;
}

QLabel#sayfa_ust_baslik {
    font-size: 20px;
    font-weight: 700;
    color: #17212B;
    background: transparent;
}

/* ---------- İade penceresi ---------- */
QDialog#iade_dialog {
    background-color: #FFFFFF;
}

QDialog#iade_dialog QLabel#iade_baslik {
    font-size: 24px;
    font-weight: 700;
    color: #17212B;
    background: transparent;
}

QDialog#iade_dialog QLabel#iade_arac {
    font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
    font-size: 14px;
    font-weight: bold;
    color: #1F4E9C;
    background: transparent;
}

QDialog#iade_dialog QLabel#iade_etiket {
    font-size: 13px;
    font-weight: 600;
    background: transparent;
}

QDialog#iade_dialog QFrame#bildirim_detay {
    background-color: #F2F4F6;
    border-radius: 10px;
}

QDialog#iade_dialog QFrame#bildirim_detay QLabel {
    background: transparent;
}

QDialog#iade_dialog QLabel#iade_durum {
    font-size: 12px;
    font-weight: 700;
    border-radius: 8px;
    padding: 7px 12px;
}

QDialog#iade_dialog QLabel#iade_durum[tur="zamaninda"] { background-color: #DDF3E8; color: #14633F; }
QDialog#iade_dialog QLabel#iade_durum[tur="erken"]     { background-color: #E1EAF7; color: #1F4E9C; }
QDialog#iade_dialog QLabel#iade_durum[tur="gec"]       { background-color: #FBD9D6; color: #8E2A22; }

QDialog#iade_dialog QLabel#iade_sonuc_baslik {
    color: #8A97A6;
    font-size: 12px;
    background: transparent;
}

QDialog#iade_dialog QLabel#iade_sonuc_tutar {
    font-size: 30px;
    font-weight: 700;
    color: #FFFFFF;
    background: transparent;
}

QDialog#iade_dialog QLabel#iade_sonuc_tutar[tur="tahsil"] { color: #F5B301; }
QDialog#iade_dialog QLabel#iade_sonuc_tutar[tur="iade"]   { color: #6EE0A5; }

QDialog#iade_dialog QLabel#iade_kural {
    font-size: 11px;
    color: #8A97A6;
    background: transparent;
}

/* ---------- Kiralama geçmişi ---------- */
QDialog#gecmis_dialog {
    background-color: #F2F4F6;
}

QLabel#rapor_detay {
    font-size: 12px;
    color: #5B6673;
}

/* ---------- Kaporta penceresi ---------- */
QDialog#kaporta_dialog {
    background-color: #F2F4F6;
}

QFrame#kaporta_cizim_alani {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E7;
    border-radius: 14px;
}

QFrame#kaporta_kart {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E7;
    border-radius: 12px;
}

QLabel#kaporta_baslik {
    font-size: 24px;
    font-weight: 700;
    background: transparent;
}

QLabel#kaporta_arac {
    font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
    font-size: 14px;
    font-weight: bold;
    color: #1F4E9C;
    background: transparent;
}

QLabel#kaporta_etiket {
    font-size: 12px;
    color: #5B6673;
    background: transparent;
}

QLabel#kaporta_parca {
    font-size: 18px;
    font-weight: 700;
    background: transparent;
}

QLabel#kaporta_ozet_baslik {
    font-size: 14px;
    font-weight: 700;
    background: transparent;
}

QLabel#kaporta_ozet {
    font-size: 13px;
    color: #17212B;
    background: transparent;
}

QScrollArea#kaporta_ozet_alani, QWidget#kaporta_ozet_icerik {
    background: transparent;
    border: none;
}

QPushButton#durum_chip {
    text-align: left;
    padding: 9px 12px;
    background-color: #FFFFFF;
    border: 1px solid #CBD2D9;
    border-left: 6px solid #CBD2D9;
    border-radius: 8px;
    font-weight: 600;
}

QPushButton#durum_chip:hover {
    background-color: #F7F8FA;
}

QPushButton#durum_chip:checked {
    background-color: #FFF3D1;
}

QPushButton#durum_chip[durum="orijinal"] { border-left: 6px solid #B8C2CC; }
QPushButton#durum_chip[durum="orijinal"]:checked { border: 1px solid #17212B; border-left: 6px solid #B8C2CC; }
QPushButton#durum_chip[durum="cizik"] { border-left: 6px solid #F5B301; }
QPushButton#durum_chip[durum="cizik"]:checked { border: 1px solid #17212B; border-left: 6px solid #F5B301; }
QPushButton#durum_chip[durum="ezik"] { border-left: 6px solid #F08A3C; }
QPushButton#durum_chip[durum="ezik"]:checked { border: 1px solid #17212B; border-left: 6px solid #F08A3C; }
QPushButton#durum_chip[durum="boyali"] { border-left: 6px solid #3C7DD9; }
QPushButton#durum_chip[durum="boyali"]:checked { border: 1px solid #17212B; border-left: 6px solid #3C7DD9; }
QPushButton#durum_chip[durum="degisen"] { border-left: 6px solid #D64545; }
QPushButton#durum_chip[durum="degisen"]:checked { border: 1px solid #17212B; border-left: 6px solid #D64545; }

QPushButton#btn_link {
    background: transparent;
    border: none;
    color: #1F4E9C;
    font-weight: 600;
    padding: 2px 0;
}

QPushButton#btn_link:hover {
    color: #2A5FB5;
}

/* ---------- Mesaj kutuları ---------- */
QMessageBox {
    background-color: #FFFFFF;
}

QMessageBox QLabel {
    background: transparent;
    min-width: 320px;
    font-size: 14px;
}

QMessageBox QPushButton {
    background-color: #17212B;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 9px 24px;
    font-weight: 600;
    min-width: 84px;
}

QMessageBox QPushButton:hover   { background-color: #263544; }
QMessageBox QPushButton:default { background-color: #1F4E9C; }
QMessageBox QPushButton:default:hover { background-color: #2A5FB5; }
'''


def stil_uygula(app):
    """Stili uygulamaya yükler. Ok ikonu geçici klasöre yazılır, konumdan bağımsız çalışır."""
    stil = STIL
    try:
        yol = os.path.join(tempfile.gettempdir(), "filo_ok_asagi.svg")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(OK_ASAGI_SVG)
        stil = stil.replace("url(assets/ok_asagi.svg)", "url(" + yol.replace("\\", "/") + ")")
    except OSError:
        # ikon yazılamazsa Qt'nin varsayılan okuyla devam et
        stil = stil.replace("image: url(assets/ok_asagi.svg);", "")
    app.setStyleSheet(stil)