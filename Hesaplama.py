"""Kiralama ve iade ücret kuralları. Kuralları değiştirmek için yalnızca aşağıdaki iki sabiti düzenlemek yeterli."""
import math
from datetime import date, datetime, timedelta

# Geç iadede, gecikilen HER GÜN için günlük ücretin kaç katı alınır (1.5 = %150)
GEC_IADE_CARPANI = 1.5
# Erken iadede, kullanılmayan günlerin ücretinin ne kadarı müşteriye geri verilir (0.8 = %80, %20 kesinti)
ERKEN_IADE_ORANI = 0.8

AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def tarih(metin):
    return datetime.strptime(metin, "%Y-%m-%d").date()


def yuvarla(sayi):
    return int(math.floor(sayi + 0.5))


def kural_metni():
    return (f"Geç iadede gecikilen her gün için günlük ücretin %{round(GEC_IADE_CARPANI * 100)}'i alınır. "
            f"Erken iadede kullanılmayan günlerin %{round(ERKEN_IADE_ORANI * 100)}'i iade edilir.")


def iade_hesapla(baslangic, bitis, iade, gunluk_ucret, ek_ucret=0):
    """Tüm parametreler date (ek_ucret ve gunluk_ucret TL). Sözlük döndürür.

    odeme_farki > 0: müşteriden ek tahsilat, < 0: müşteriye geri ödeme.
    net_gelir: kiralamadan şirkete kalan toplam tutar.
    """
    planlanan_gun = max(1, (bitis - baslangic).days)
    gercek_gun = max(1, (iade - baslangic).days)
    planlanan_tutar = planlanan_gun * gunluk_ucret

    gec_gun = max(0, (iade - bitis).days)
    erken_gun = max(0, planlanan_gun - gercek_gun) if iade < bitis else 0

    gec_ucret = yuvarla(gec_gun * gunluk_ucret * GEC_IADE_CARPANI)
    iade_tutari = yuvarla(erken_gun * gunluk_ucret * ERKEN_IADE_ORANI)
    ek_ucret = int(ek_ucret or 0)

    odeme_farki = gec_ucret + ek_ucret - iade_tutari
    return {
        "planlanan_gun": planlanan_gun,
        "gercek_gun": gercek_gun,
        "planlanan_tutar": planlanan_tutar,
        "erken_gun": erken_gun,
        "gec_gun": gec_gun,
        "gec_ucret": gec_ucret,
        "iade_tutari": iade_tutari,
        "ek_ucret": ek_ucret,
        "odeme_farki": odeme_farki,
        "net_gelir": planlanan_tutar + odeme_farki,
        "durum": "gec" if gec_gun else ("erken" if erken_gun else "zamaninda"),
    }


# ------------------------------------------------------------------ kayıt sorguları
def tamamlananlar(kayitlar):
    return [k for k in kayitlar if k.get("durum") == "tamamlandi"]


def kayit_tarihi(kayit):
    """Bir kaydın hangi döneme ait sayılacağı: iade tarihi, aktifse başlangıç."""
    return tarih(kayit.get("iade_tarihi") or kayit["baslangic"])


def donem_filtrele(kayitlar, donem, bugun=None):
    bugun = bugun or date.today()
    if donem == "bu_ay":
        return [k for k in kayitlar if kayit_tarihi(k).strftime("%Y-%m") == bugun.strftime("%Y-%m")]
    gun = {"son_30": 30, "son_90": 90}.get(donem)
    if gun:
        sinir = bugun - timedelta(days=gun)
        return [k for k in kayitlar if kayit_tarihi(k) >= sinir]
    return list(kayitlar)


def gelir_ozeti(kayitlar):
    """Sadece tamamlanmış kiralamalar gerçekleşen gelir sayılır."""
    t = tamamlananlar(kayitlar)
    return {
        "adet": len(t),
        "net_gelir": sum(k.get("net_gelir") or 0 for k in t),
        "planlanan": sum(k.get("planlanan_tutar") or 0 for k in t),
        "gec_ucret": sum(k.get("gec_ucret") or 0 for k in t),
        "ek_ucret": sum(k.get("ek_ucret") or 0 for k in t),
        "iade_tutari": sum(k.get("iade_tutari") or 0 for k in t),
        "aktif_adet": sum(1 for k in kayitlar if k.get("durum") == "aktif"),
        "aktif_tutar": sum(k.get("planlanan_tutar") or 0 for k in kayitlar if k.get("durum") == "aktif"),
    }


def aylik_gelir(kayitlar, bugun=None, ay_sayisi=6):
    """[('Ara 26', 123000, kiralama_sayisi), ...] son ay_sayisi ay, veri olmayan aylar 0."""
    bugun = bugun or date.today()
    toplam, adet = {}, {}
    for k in tamamlananlar(kayitlar):
        anahtar = kayit_tarihi(k).strftime("%Y-%m")
        toplam[anahtar] = toplam.get(anahtar, 0) + (k.get("net_gelir") or 0)
        adet[anahtar] = adet.get(anahtar, 0) + 1
    sonuc = []
    yil, ay = bugun.year, bugun.month
    for _ in range(ay_sayisi):
        anahtar = f"{yil}-{ay:02d}"
        sonuc.append((f"{AYLAR[ay - 1]} {str(yil)[2:]}", toplam.get(anahtar, 0), adet.get(anahtar, 0)))
        ay -= 1
        if ay == 0:
            ay, yil = 12, yil - 1
    return sonuc[::-1]
