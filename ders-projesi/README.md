# AKANA Roket Yer İstasyonu — Programlama Dersi Proje Ödevi

**Konu:** Serbest konu (yönerge madde 7) — öğretim elemanı onayı **alındı**.
**Tema:** TEKNOFEST 2026 A3 Yüksek İrtifa yarışması için roket yer istasyonu.

Program, bir roket uçuşunun telemetrisini (irtifa, hız, basınç, sıcaklık, ivme, yönelim) **simülasyonla üretir**,
uçuş olaylarını (kalkış, motor sönmesi, apogee, paraşütler, iniş) bu veriden **kendi algoritmasıyla bulur**,
yarışma şartnamesindeki kurallara göre **kontrol eder**, telemetriyi seri port **paketleri** olarak gösterir/çözer
ve verileri **CSV** olarak kaydedip yükler. Web arayüzü Streamlit ile, ilk sürüm terminal menüsü olarak yazıldı.

Bütün veriler simülasyonla üretilir (mock data). Gerçek kişisel bilgi kullanılmaz.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `cekirdek.py` | Bütün hesaplar: girdi doğrulama, fizik, simülasyon, olay algılama, şartname, paket ve CSV işlemleri. Üçüncü parti kütüphane içermez. |
| `terminal.py` | Menülü terminal sürümü (`input()` / `print()` + `tabulate`). |
| `uygulama.py` | Streamlit web arayüzü + matplotlib grafikleri. |
| `tests/test_proje.py` | 13 otomatik test (hatalı girişlerde çökmeme ve kullanıcı girişi dâhil). |
| `gorseller/` | AKANA logosu (`akana_logo.png`, sekme simgesi `akana_ikon.png`, vektör `akana_logo.svg`). |
| `KOD_ANLATIMI.md` | Python'da çalıştırma adımları, sık hatalar ve videoda okunabilecek fonksiyon fonksiyon kod anlatımı. |
| `VIDEO_SUNUM_PLANI.md` | 10 dakikalık video için bölüm bölüm konuşma planı. |

## Kullanıcı girişi

Program açılınca önce **operatör girişi** ister (web ve terminal). Hesaplar örnek (mock) hesaplardır:

| Kullanıcı adı | Şifre | Rol |
|---|---|---|
| `operator` | `akana2026` | Operatör |
| `hakem` | `teknofest26` | Hakem |

Şifreler kodda düz metin olarak değil, "tuz + şifre"nin SHA-256 özeti olarak saklanır (`cekirdek.py` → `KULLANICILAR`).
Yanlış kullanıcı adı ile yanlış şifre aynı mesajı verir. **3 hatalı denemede** terminal kapanır, web girişi 30 saniye kilitlenir.

## Kurulum ve çalıştırma

Python 3.10 veya üstü gerekir.

```bash
pip install -r requirements.txt
```

Web arayüzü (tarayıcıda açılır):

```bash
streamlit run uygulama.py
```

Terminal sürümü:

```bash
python terminal.py
```

Testler:

```bash
python -m pytest -q
```

## Yönergeye uygunluk

| Yönerge maddesi | Nerede |
|---|---|
| **Değişkenler ve veri tipleri** | `cekirdek.py` 18–41: `float` (FT_BASINA_M, YERCEKIMI), `int` (RAMPA_YUKSEKLIGI_M), `tuple`, `dict`, `set`; satırlar `dict`, `str` paketler, `bool` dönüşler |
| **Girdi–çıktı** | `terminal.py`: `input()` (19, 90, 99, 111, 137) ve `print()`; dosyaya yazma/okuma (`csv_kaydet`, `csv_yukle`); `uygulama.py`: `text_input`, `slider`, `file_uploader`, `download_button` |
| **if / elif / else** | `cekirdek.py` `gercek_durum` (uçuşun 6 aşaması), `faz_bul` (7 faz), `sartname_kontrol`; `terminal.py` `main` menü seçimi |
| **for** | `hareketli_ortalama`, `olaylari_bul`, `saglama_toplami`, `csv_metni_oku` |
| **while** | `ucus_simule_et` (`while True` + `break`), `olaylari_bul` (apogee onayı), `terminal.py` `sayi_sor` ve ana menü |
| **break** | `ucus_simule_et` (iniş sonrası dur), `olaylari_bul` (olay bulununca dur), `en_yakin_satir`, menüden çıkış |
| **continue** | `ucus_simule_et` (kaybolan paket atlanır), `olaylari_bul` (ikincil paraşüt), `csv_metni_oku` (hatalı satır atlanır), menü |
| **Karakter dizileri** | `paket_olustur` / `paket_coz`: `startswith`, `count`, `split`, `join`, `strip`, `upper`, f-string; `saglama_toplami` (`ord`, XOR) |
| **Listeler** | telemetri satırları, `hareketli_ortalama`, hata listeleri, `kayip_paketleri_bul` |
| **Demetler** | `FAZLAR`, `SUTUN_SIRASI`, roket şeklinin `(x, y)` köşeleri (`ROKET_SEKLI`, `noktalari_dondur`), `sayi_cevir` ve `paket_coz` dönüşü `(başarılı, değer)`, şartname sonuçları `(kural, ölçülen, sonuç)` |
| **Sözlükler** | `KULLANICILAR` (sözlük içinde sözlük), `SARTNAME`, her telemetri satırı, `olaylar`, `ozet`, uçuş planı, terminal `durum`, arayüz `RENK` |
| **Kümeler** | `ZORUNLU_SUTUNLAR - set(basliklar)` (eksik sütun), `gorulen_siralar` (tekrar eden paket), `beklenenler - gelenler` (kayıp paket), terminal `veri_gereken`, *Baştan başlat*'ta silinmeyecek anahtarlar (`korunacaklar`) |
| **Fonksiyon: parametre, varsayılan değer, return** | Ör. `noktalari_dondur(noktalar, aci_derece, merkez=(0.0, 0.0))` döndürülmüş nokta listesi döndürür; `ucus_simule_et(hedef_ft=20000, yanma_suresi_s=4.0, ornek_hz=5, ...)` liste döndürür; `sayi_cevir(metin, en_az=None, en_cok=None, tam_sayi=False)` demet döndürür; `olaylari_bul(satirlar, kalkis_esigi_m=20.0, ...)` sözlük döndürür |
| **Üçüncü parti kütüphane** | `streamlit` (web arayüzü), `matplotlib` (grafik), `tabulate` (terminal tablosu) |
| **Not 1: hatalı girişte çökmeme** | Kullanıcı girişi: `kullanici_adi_kontrol` (boş, 3–20 karakter, yalnızca harf/rakam), `giris_dogrula` (yanlış ad/şifre), `kalan_deneme` + 3 denemede kilit; `sayi_cevir` (boş, harf, `nan`, aralık dışı, ondalık/tam sayı), `paket_coz` (6 ayrı hata türü), `csv_metni_oku` (eksik sütun, hücre sayısı, sayı olmayan değer, tekrar eden sıra), dosya hataları (`try/except OSError`), Ctrl+C / Ctrl+D; kalkmayan roket gibi uç durumlar |
| **Not 2: temel işlemler kendi fonksiyonlarımızla** | Fizik, filtre, olay algılama, şartname, sağlama toplamı, CSV ayrıştırma `cekirdek.py`'de elle yazıldı; `csv`, `numpy`, `pandas` kullanılmadı; şifre özeti için yalnızca standart kütüphanedeki `hashlib`. Kütüphaneler yalnızca arayüz/grafik/tablo için. |
| **Not 3: kendi tema** | Roket yer istasyonu; TEKNOFEST A3 şartname kuralları |
| **Not 4: Streamlit** | `uygulama.py`; önce `terminal.py` ile geliştirildi |
| **Gizlilik** | Yalnızca simülasyon verisi |

## Öğretim elemanı onayı (serbest konu)

Bu proje yönergenin **7. Serbest Konu** maddesi kapsamındadır; öğretim elemanından onay alınmıştır.

## Sınırlılıklar ve geliştirme fikirleri

- Uçuş modeli hava direncini ve rüzgârı ihmal eder; gerçek uçuşta apogee daha düşük olur.
- Yönelim yalnızca pitch (yataydan açı); yaw ve roll yok. Pitch, hız vektörünün yönünden hesaplanır (yerçekimi dönüşü).
- Olay algılama eşikleri (20 m, 0,5 g, −15 m/s, −12 m/s) bu simülasyona göre seçildi; gerçek veride ayar gerekir.
- Veri gerçek telsizden değil simülasyondan gelir. Takımın asıl yer istasyonu (`../yer-istasyonu/`) seri porttan okur;
  bu ödev onun sadeleştirilmiş, eğitim amaçlı sürümüdür.
- Geliştirme: gerçek seri port okuma (pyserial), birden fazla uçuşu karşılaştırma, harita üzerinde iz gösterimi.
