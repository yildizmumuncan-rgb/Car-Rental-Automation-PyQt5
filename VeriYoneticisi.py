import json
DOSYA="veriler.json"

def veri_yukle():
    try:
        with open(DOSYA,"r",encoding="utf-8") as f:
            content =f.read().strip()
            if not content:
                print("JSON hatasi")
                return []
        return json.loads(content)
    except FileNotFoundError:
        print(str(DOSYA)+" bulunamadi, yeni liste olusturuluyor")
        return []
    except json.JSONDecodeError:
        print("Veri dosyasi bozuk. Bos liste ile devam ediliyor")
        return []
def veri_kaydet(arac_listesi):
    try:
        with open(DOSYA,"w",encoding="utf-8") as f:
            json.dump(arac_listesi, f ,indent=4,ensure_ascii=False)
    except IOError as e:
        print("Dosya yazilirken hata olustu: "+str(e))
