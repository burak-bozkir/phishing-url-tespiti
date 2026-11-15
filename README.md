# Phishing URL Tespiti: Veriden Tahmine

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/burak-bozkir/phishing-url-tespiti/blob/main/phishing_tespiti.ipynb)

Bir URL'nin yalnızca yazılışından elde edilen yapısal özellikler kullanılarak bağlantının **phishing (oltalama)** mı **güvenli** mi olduğunu tahmin eden, yorumlanabilir bir makine öğrenmesi modeli.

**TNC Group / Software Persona — Yapay Zeka Mesleki Gelişim Programı, Basitleştirilmiş Python Eğitimi, 1. Proje**
Hazırlayan: Burak Bozkır · Kasım 2026

| | |
|---|---|
| **Model** | `DecisionTreeClassifier` (scikit-learn) |
| **Veri** | 328 URL (168 güvenli, 160 phishing) |
| **Başarı** | %80,8 ± 3,1 → alan adı özellikleriyle **%84,1 ± 1,2** (5 katlı çapraz doğrulama) |
| **Araçlar** | Python, Google Colab, pandas, NumPy, Matplotlib, scikit-learn |

---

## 1. Problem Tanımı

**Problem cümlesi:** Bir URL'nin yapısal özelliklerinden (uzunluk, nokta sayısı, HTTPS kullanımı, IP adresi, `@` işareti, tire sayısı, şüpheli kelimeler) URL'nin phishing mi güvenli mi olduğunu tahmin etmek.

| | |
|---|---|
| **Alan** | Siber güvenlik — oltalama (phishing) saldırılarının tespiti |
| **Hedef değişken (y)** | `etiket` — 0: güvenli, 1: phishing |
| **Problem türü** | İkili sınıflandırma. Çıktı bir sayı değil, iki sınıftan biri olduğu için `LinearRegression` yerine `DecisionTreeClassifier` kullanılmıştır. |

**Gerekçe:** Phishing, siber saldırıların en yaygın başlangıç noktalarından biridir. Saldırganlar sahte bir bağlantıyı e-posta, SMS veya sosyal medya üzerinden gönderir ve kullanıcının şifresini, kart bilgisini ya da kurumsal hesabını ele geçirmeye çalışır. Bir URL'nin açılmadan önce yalnızca yapısına bakılarak riskli olarak işaretlenmesi hem bireysel kullanıcıları hem de kurumların güvenlik operasyon ekiplerini (SOC) korur: kullanıcı bağlantıyı açmadan uyarılır, analist ise çok sayıda bağlantı arasından incelenmesi gerekenleri hızla ayırabilir. Bu proje, böyle bir ön filtrenin basit özellikler ve yorumlanabilir bir modelle ne ölçüde başarılı olabileceğini ölçmeyi amaçlar.

**Başarı ölçütü**
- Görülmemiş veride **%80 veya üzeri doğruluk**
- Kullanıcının girdiği bir URL için anında ve gerekçeli uyarı veren bir uygulama

**Kapsam ve sınırlar**
- Yalnızca URL **metni** incelenir; sayfa içeriği, sertifika veya alan adı yaşı kullanılmaz.
- Kısaltılmış URL'ler (bit.ly vb.) gerçek adresi gizlediği için modeli yanıltabilir.
- Phishing URL'leri hiçbir aşamada tarayıcıda açılmamıştır.

## 2. Veri

| Sınıf | Kaynak | Adet |
|---|---|---|
| **Güvenli (0)** | Bankalar, e-Devlet ve kamu kurumları, üniversiteler, e-ticaret, haber ve dokümantasyon sitelerinden elle oluşturulan liste. Modelin yüzeysel kalıplar öğrenmesini önlemek için gerçek giriş sayfaları (`github.com/login`) ve tire içeren gerçek alan adları (`coca-cola.com`) bilinçli olarak eklenmiştir. | 169 |
| **Phishing (1)** | [OpenPhish](https://openphish.com) herkese açık listesi (10.11.2026 tarihli 300 URL) içinden `random.seed(42)` ile rastgele seçilen URL'ler | 169 |

**Temizleme:** Eksik değer, tekrar eden kayıt ve geçersiz URL bulunmamıştır. Bir saldırgana ait aynı alan adından 10 URL tespit edilmiştir; modelin belirli bir siteyi ezberlemesini önlemek için her alan adından en fazla 2 URL tutulmuş ve 10 satır silinmiştir. Temiz veri seti **328 URL**'den (168 güvenli, 160 phishing) oluşur.

## 3. Yöntem

**Temel özellikler** (`ozellik_cikar()`)

| Özellik | Açıklama | Gerekçe |
|---|---|---|
| `url_uzunluk` | Karakter sayısı | Phishing URL'leri gerçek adresi gizlemek için genellikle uzundur |
| `nokta_sayisi` | `.` sayısı | Çok sayıda alt alan adı tanıdık bir markayı taklit etmek için kullanılır |
| `https_var` | `https` ile başlıyor mu (0/1) | Yokluğu risk işaretidir, ancak varlığı güvence değildir |
| `ip_iceriyor` | Alan adı yerine IP adresi (0/1) | Meşru siteler nadiren çıplak IP kullanır |
| `at_isareti` | `@` var mı (0/1) | `@` öncesindeki kısım tarayıcıda yok sayılır |
| `tire_sayisi` | `-` sayısı | `banka-giris-dogrula.com` gibi taklit alan adları |
| `supheli_kelime` | login, verify, secure, account, update (0/1) | Güven ve aciliyet uyandırmaya yönelik kelimeler |

**İyileştirme: alan adı özellikleri** (`alan_ozellikleri()`) — Hata analizi, ayırt edici bilginin URL'nin tamamından çok alan adında bulunduğunu göstermiştir. Bu nedenle model korunarak alan adından 5 özellik eklenmiştir: `alan_uzunluk`, `alan_rakam`, `alan_tire`, `ucretsiz_host` (`pages.dev`, `vercel.app` gibi), `ucuz_uzanti` (`.xyz`, `.top`, `.vip` gibi). Listeler, veri sızıntısını önlemek için veri setine bakılmadan genel güvenlik bilgisine göre hazırlanmıştır.

**Model ve değerlendirme:** Veri %75 eğitim / %25 test olarak `stratify` ile bölünmüştür. 82 URL'lik test setinde tek bir URL doğruluğu 1,2 puan değiştirdiğinden, başarı 5 katlı çapraz doğrulamayla raporlanmıştır. Ağaç derinliği çapraz doğrulamayla seçilmiştir (temel model 3, iyileştirilmiş model 4).

## 4. Sonuçlar

| Ölçüm | Temel model (7 özellik) | İyileştirilmiş model (12 özellik) |
|---|---|---|
| Doğruluk, 5 katlı çapraz doğrulama | %80,8 ± 3,1 | **%84,1 ± 1,2** |
| Doğruluk, aynı test bölmesi (82 URL) | %70,7 | **%90,2** |
| Kaçırılan phishing (40 URL) | 9 | **5** |
| Yanlış alarm (42 güvenli URL) | 15 | **3** |
| Yanlış alarm, eğitimde olmayan 20 gerçek site (`.dev`, `.io`, `github.io`) | 5 | **2** |

<p align="center">
  <img src="grafikler/3_isaret_oranlari.png" width="48%" alt="Uyarı işaretlerine göre phishing oranı">
  <img src="grafikler/6_asiri_ogrenme.png" width="48%" alt="Ağaç derinliğine göre eğitim ve doğrulama başarısı">
</p>

**Bulgular**
- HTTPS kullanmayan URL'lerin tamamı, iki veya daha fazla tire içerenlerin %91'i phishing'dir.
- `@` işareti ve şüpheli kelimeler güncel veride ayırt edici değildir; model bu özelliklere önem vermemiştir.
- Ağaç derinleştikçe eğitim başarısı %91'e çıkarken görülmemiş verideki başarı düşmektedir (aşırı öğrenme).
- İyileştirilmiş modelin en önemli özelliği alan adı uzunluğudur (önem 0,55).

**Uygulama:** `tahmin_et()` girilen URL için gerekçeli bir uyarı üretir. `url_kontrol()` adımı URL olmayan girdileri (`merhaba`), şeması eksik adresleri (`google.com`) ve http/https dışındaki şemaları tahmin öncesinde reddeder.

**Çıkarım:** Model bir **ön filtre** olarak kullanılabilir, ancak tek başına bir güvenlik aracı değildir. Kısa, tiresiz ve HTTPS kullanan phishing adresleri yapısal olarak gerçek sitelerden ayırt edilememektedir. Alan adı yaşı ve kara liste kontrolleri gibi ek bilgilerle geliştirilebilir.

## 5. Proje Yapısı

```
├── phishing_tespiti.ipynb       Ana not defteri: veri, analiz, model, değerlendirme, uygulama
├── data/
│   ├── kaynak/
│   │   ├── guvenli_urller.txt   169 güvenli URL
│   │   └── openphish_feed.txt   OpenPhish listesi, 300 URL (10.11.2026)
│   ├── urls_ham.csv             Ham veri: 338 URL, 7 özellik + etiket
│   └── urls.csv                 Temizlenmiş veri: 328 URL
├── scripts/
│   └── veri_olustur.py          Kaynak listelerden ham veri setini üretir
├── grafikler/                   Not defterinin ürettiği grafikler
└── requirements.txt
```

## 6. Çalıştırma

**Google Colab:** Yukarıdaki *Open in Colab* düğmesiyle not defteri açılır ve *Çalışma zamanı → Tümünü çalıştır* seçilir. Veri bu depodan otomatik olarak indirilir; dosya yüklemeye gerek yoktur. Bölüm 6.3'teki hücre kullanıcıdan URL girişi bekler; boş giriş uygulamayı sonlandırır.

**Yerel ortam:**

```bash
python -m venv .venv
```

```bash
.venv/Scripts/python.exe -m pip install -r requirements.txt ipykernel
```

Not defteri VS Code veya Jupyter'de `.venv` çekirdeğiyle açılır; veri `data/` klasöründen okunur. Ham veri setini yeniden üretmek için:

```bash
.venv/Scripts/python.exe scripts/veri_olustur.py
```

## Güvenlik Notu

Bu depodaki phishing URL'leri yalnızca metin olarak işlenmiştir ve **tarayıcıda açılmamalıdır**. Veri OpenPhish'in herkese açık listesinden alınmıştır; hiçbir siteye istek gönderilmemiştir.
