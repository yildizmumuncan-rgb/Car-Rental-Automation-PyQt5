import json
import os

KLASOR = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.path.join(KLASOR, "veriler.json")
KATALOG_DOSYASI = os.path.join(KLASOR, "katalog.json")
KIRALAMA_DOSYASI = os.path.join(KLASOR, "kiralamalar.json")

# Başlangıç önerileri. Yeni yazılan marka/modeller katalog.json'a eklenip burayı büyütür.
VARSAYILAN_KATALOG = {
    "Audi": ["A3", "A4", "A6", "Q2", "Q3", "Q5"],
    "BMW": ["1 Serisi", "3 Serisi", "5 Serisi", "320i", "520i", "X1", "X3", "X5"],
    "Citroen": ["C3", "C4", "C-Elysee", "C5 Aircross", "Berlingo"],
    "Dacia": ["Duster", "Sandero", "Jogger", "Logan"],
    "Fiat": ["Egea", "Doblo", "Fiorino", "500", "Panda"],
    "Ford": ["Focus", "Fiesta", "Puma", "Kuga", "Courier", "Transit"],
    "Honda": ["Civic", "City", "HR-V", "CR-V", "Jazz"],
    "Hyundai": ["i10", "i20", "Accent", "Elantra", "Bayon", "Kona", "Tucson"],
    "Kia": ["Picanto", "Rio", "Ceed", "Stonic", "Sportage", "Sorento"],
    "Mazda": ["2", "3", "CX-5"],
    "Mercedes-Benz": ["A 180", "C 180", "E 200", "CLA", "GLA", "Vito"],
    "Nissan": ["Micra", "Juke", "Qashqai", "X-Trail"],
    "Opel": ["Corsa", "Astra", "Mokka", "Insignia", "Grandland"],
    "Peugeot": ["208", "301", "308", "2008", "3008", "5008"],
    "Renault": ["Clio", "Megane", "Symbol", "Taliant", "Captur", "Austral"],
    "Seat": ["Ibiza", "Leon", "Arona", "Ateca"],
    "Skoda": ["Fabia", "Octavia", "Superb", "Kamiq", "Karoq", "Kodiaq"],
    "Suzuki": ["Swift", "Vitara"],
    "Tesla": ["Model 3", "Model Y"],
    "Togg": ["T10X"],
    "Toyota": ["Yaris", "Corolla", "Auris", "C-HR", "RAV4", "Hilux"],
    "Volkswagen": ["Polo", "Golf", "Passat", "T-Roc", "Tiguan", "Caddy"],
    "Volvo": ["S60", "XC40", "XC60"],
}


def veri_yukle():
    try:
        with open(DOSYA, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print("JSON hatasi")
                return []
        return json.loads(content)
    except FileNotFoundError:
        print(str(DOSYA) + " bulunamadi, yeni liste olusturuluyor")
        return []
    except json.JSONDecodeError:
        print("Veri dosyasi bozuk. Bos liste ile devam ediliyor")
        return []


def veri_kaydet(arac_listesi):
    try:
        with open(DOSYA, "w", encoding="utf-8") as f:
            json.dump(arac_listesi, f, indent=4, ensure_ascii=False)
    except IOError as e:
        print("Dosya yazilirken hata olustu: " + str(e))


def _marka_anahtari(katalog, marka):
    """Büyük/küçük harf farkına bakmadan katalogdaki marka adını bulur."""
    for ad in katalog:
        if ad.casefold() == marka.casefold():
            return ad
    return None


def katalog_ekle(katalog, marka, model):
    """Katalogda yoksa ekler. (marka_adi, model_adi, yeni_marka_mi, yeni_model_mi) döner."""
    yeni_marka = False
    ad = _marka_anahtari(katalog, marka)
    if ad is None:
        ad = marka
        katalog[ad] = []
        yeni_marka = True
    for m in katalog[ad]:
        if m.casefold() == model.casefold():
            return ad, m, yeni_marka, False
    katalog[ad].append(model)
    return ad, model, yeni_marka, True


def katalog_yukle(arac_listesi=()):
    """Hazır liste + katalog.json + mevcut araçlardaki marka/modeller birleştirilir."""
    katalog = {m: list(l) for m, l in VARSAYILAN_KATALOG.items()}

    try:
        with open(KATALOG_DOSYASI, "r", encoding="utf-8") as f:
            kayitli = json.load(f)
        if not isinstance(kayitli, dict):
            kayitli = {}
    except (OSError, json.JSONDecodeError):
        kayitli = {}

    for marka, modeller in kayitli.items():
        for model in modeller:
            if marka and model:
                katalog_ekle(katalog, marka, model)

    for arac in arac_listesi:
        marka, model = (arac.get("marka") or "").strip(), (arac.get("model") or "").strip()
        if marka and model:
            katalog_ekle(katalog, marka, model)
    return katalog


def katalog_kaydet(katalog):
    try:
        with open(KATALOG_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(katalog, f, indent=4, ensure_ascii=False, sort_keys=True)
    except IOError as e:
        print("Katalog yazilirken hata olustu: " + str(e))


def kiralama_yukle():
    """Kiralama geçmişi (aktif ve tamamlanan kayıtlar)."""
    try:
        with open(KIRALAMA_DOSYASI, "r", encoding="utf-8") as f:
            veri = json.load(f)
        return veri if isinstance(veri, list) else []
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        print("Kiralama dosyasi okunamadi, bos liste ile devam ediliyor")
        return []


def kiralama_kaydet(kayitlar):
    try:
        with open(KIRALAMA_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(kayitlar, f, indent=4, ensure_ascii=False)
    except IOError as e:
        print("Kiralama kayitlari yazilirken hata olustu: " + str(e))
