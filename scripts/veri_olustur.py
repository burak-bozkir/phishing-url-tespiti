"""
Aşama 2 (2. Gün): Ham veri setini oluşturur.

Ne yapar?
  1. Güvenli URL listesini okur   -> etiket = 0
  2. OpenPhish listesini okur     -> içinden rastgele N tane seçer, etiket = 1
  3. Her URL için 7 özelliği çıkarır (ozellik_cikar fonksiyonu)
  4. Sonucu data/urls_ham.csv dosyasına yazar

ÖNEMLİ: URL'ler sadece METİN olarak işlenir. Hiçbir siteye bağlanılmaz.

Çalıştırma (proje-1 klasöründen):
  python scripts/veri_olustur.py
"""

import csv
import random
import re
from pathlib import Path

# --- Ayarlar -------------------------------------------------------------
PROJE = Path(__file__).resolve().parent.parent
GUVENLI_DOSYA = PROJE / "data" / "kaynak" / "guvenli_urller.txt"
PHISHING_DOSYA = PROJE / "data" / "kaynak" / "openphish_feed.txt"
CIKTI_DOSYA = PROJE / "data" / "urls_ham.csv"

TOHUM = 42          # aynı rastgele seçimi tekrar üretebilmek için

SUPHELI_KELIMELER = ["login", "verify", "secure", "account", "update"]


# --- Özellik çıkarma -----------------------------------------------------
def ozellik_cikar(url):
    """Bir URL metnini 7 sayısal özelliğe çevirir."""
    url_kucuk = url.lower()
    return {
        "url_uzunluk": len(url),
        "nokta_sayisi": url.count("."),
        "https_var": int(url.startswith("https")),
        "ip_iceriyor": int(bool(re.search(r"\d+\.\d+\.\d+\.\d+", url))),
        "at_isareti": int("@" in url),
        "tire_sayisi": url.count("-"),
        "supheli_kelime": int(any(k in url_kucuk for k in SUPHELI_KELIMELER)),
    }


def satirlari_oku(dosya):
    """Dosyadaki boş olmayan satırları liste olarak döndürür."""
    with open(dosya, encoding="utf-8") as f:
        return [satir.strip() for satir in f if satir.strip()]


# --- Ana akış ------------------------------------------------------------
def main():
    guvenli = satirlari_oku(GUVENLI_DOSYA)
    tum_phishing = satirlari_oku(PHISHING_DOSYA)

    # Güvenli URL sayısı kadar phishing seçiyoruz -> dengeli veri
    phishing_adet = min(len(guvenli), len(tum_phishing))
    random.seed(TOHUM)
    phishing = random.sample(tum_phishing, phishing_adet)

    satirlar = []
    for url in guvenli:
        satirlar.append({"url": url, **ozellik_cikar(url), "etiket": 0})
    for url in phishing:
        satirlar.append({"url": url, **ozellik_cikar(url), "etiket": 1})

    sutunlar = list(satirlar[0].keys())
    with open(CIKTI_DOSYA, "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=sutunlar)
        yazici.writeheader()
        yazici.writerows(satirlar)

    print(f"Güvenli URL : {len(guvenli)}")
    print(f"Phishing URL: {len(phishing)} (toplam {len(tum_phishing)} içinden)")
    print(f"Toplam satır: {len(satirlar)}")
    print(f"Kaydedildi  : {CIKTI_DOSYA}")


if __name__ == "__main__":
    main()
