# Python'da Çalıştırma ve Kod Anlatımı

Bu dosya iki şey içerir: (1) programı kendi bilgisayarında Python ile çalıştırma adımları,
(2) videoda kodu anlatırken okuyabileceğin, fonksiyon fonksiyon hazırlanmış açıklamalar.

---

## 1. Kurulum (bir kez yapılır)

1. **Python 3.10 veya üstü** kurulu olmalı: https://www.python.org/downloads/
   Kurulumun ilk ekranında **"Add Python to PATH"** kutusunu işaretle.
2. **VS Code** (önerilen): https://code.visualstudio.com → içinden *Python* eklentisini kur.
3. Zip'i bir klasöre çıkar, ör. `C:\AKANA\ders-projesi`.
4. VS Code'da **File → Open Folder** ile `ders-projesi` klasörünü aç.
5. **Terminal → New Terminal** ile alttaki terminali aç ve kütüphaneleri kur:

```bash
python -m pip install -r requirements.txt
```

Bu komut streamlit, matplotlib, tabulate ve pytest kütüphanelerini kurar (internet gerekir, 1–2 dakika).

## 2. Çalıştırma

**a) Terminal sürümü** (programın ilk hâli; `input()` ile çalışır):

```bash
python terminal.py
```

Giriş: kullanıcı adı `operator`, şifre `akana2026` (şifre yazarken ekranda görünmez, normaldir).
Sonra menüden `1` ile simülasyon üret, `2` ile özet, `0` ile çık.

**b) Web arayüzü** (Streamlit; tarayıcıda açılır):

```bash
python -m streamlit run uygulama.py
```

Tarayıcı kendiliğinden açılmazsa terminaldeki `http://localhost:8501` adresine tıkla.
Kapatmak için terminalde `Ctrl + C`.

**c) Testler** (isteğe bağlı, videoda göstermek iyi olur):

```bash
python -m pytest -q
```

`13 passed` yazmalı.

### Sık karşılaşılan hatalar

| Hata | Çözüm |
|---|---|
| `'python' is not recognized` | Python PATH'e eklenmemiş. `py` dene (`py terminal.py`) ya da Python'u "Add to PATH" ile yeniden kur. |
| `'pip' is not recognized` | `python -m pip install -r requirements.txt` kullan (yukarıdaki gibi). |
| `'streamlit' is not recognized` | `python -m streamlit run uygulama.py` kullan. |
| `ModuleNotFoundError: No module named 'tabulate'` | Kurulum adımı (5) yapılmamış ya da VS Code başka bir Python seçmiş. Sağ alttaki Python sürümüne tıklayıp kurulumu yaptığın sürümü seç. |
| `No such file or directory: 'terminal.py'` | Terminal yanlış klasörde. `cd C:\AKANA\ders-projesi` ile klasöre gir. |
| Streamlit ilk açılışta e-posta soruyor | Boş bırakıp Enter'a bas. |

---

## 3. Kod anlatımı (video 3. bölüm)

> Anlatım sırası: önce `cekirdek.py` (asıl iş burada), sonra kısaca `terminal.py` ve `uygulama.py`.
> Her fonksiyon için üç şey söyle: **ne yapar, hangi parametreleri alır, ne döndürür.**

### Genel yapı (giriş cümlesi)

> "Programı üç dosyaya ayırdım. `cekirdek.py` bütün hesapları yapıyor ve hiçbir üçüncü parti kütüphane kullanmıyor.
> `terminal.py` ve `uygulama.py` sadece arayüz; ikisi de aynı çekirdek fonksiyonları çağırıyor.
> Fonksiyonları `return` ile yazdığım için terminalden web'e geçmek kolay oldu."

### `cekirdek.py`

**Sabitler (satır 19–42)**
> "En başta sabitleri tanımladım. `FT_BASINA_M` ve `YERCEKIMI` float, `RAMPA_YUKSEKLIGI_M` int.
> `FAZLAR` bir **demet**, çünkü uçuş fazlarının sırası değişmemeli. `SARTNAME` bir **sözlük**: kural adından sınır değerine.
> `ZORUNLU_SUTUNLAR` bir **küme**: CSV dosyasında bulunması gereken sütunlar; küme farkıyla eksik sütunu buluyorum."

**`sayi_cevir(metin, en_az=None, en_cok=None, tam_sayi=False)`** — satır 48
- Ne yapar: Kullanıcının yazdığı metni sayıya çevirir.
- Parametreler: `metin`; izin verilen aralık `en_az`, `en_cok` (varsayılan `None` = sınır yok); `tam_sayi` (varsayılan `False`).
- Döndürür: `(True, sayı)` ya da `(False, hata mesajı)` demeti.
> "Önce boşlukları siliyor ve virgülü noktaya çeviriyor, böylece `4,5` da kabul ediliyor. Boşsa hata döndürüyor.
> `float()` çevirmesini `try/except ValueError` içine aldım: kullanıcı `abc` yazarsa program çökmüyor, 'bir sayı değil' mesajı dönüyor.
> Sonra `if` ile aralık kontrolü yapıyorum. Programdaki bütün sayı girişleri bu fonksiyondan geçiyor."

**Kullanıcı girişi** — satır 85–131
> "`KULLANICILAR` sözlük içinde sözlük: her kullanıcı adının altında tuz, şifre özeti ve rol var.
> Şifreyi kodda düz yazmadım; `sifre_ozeti` fonksiyonu tuz ile şifreyi birleştirip SHA-256 özetini alıyor."
- `kullanici_adi_kontrol(kullanici_adi)` → `(geçerli_mi, ad veya hata)`. "`for` döngüsüyle her karakterin harf veya rakam olup olmadığına bakıyor; uygun olmayan karakteri mesajda söylüyor."
- `giris_dogrula(kullanici_adi, sifre, kullanicilar=KULLANICILAR)` → `(True, rol)` veya `(False, hata)`. "Yanlış kullanıcı adı ile yanlış şifre aynı mesajı veriyor; böylece hangi adın var olduğu anlaşılmıyor."
- `kalan_deneme(yanlis_sayisi, azami=3)` → kalan hak sayısı. "3 yanlışta giriş kilitleniyor."

**`basinc_hesapla`, `irtifa_hesapla`, `sicaklik_hesapla`** — satır 136–153
> "Standart atmosfer formülleri. `zemin_m` varsayılan parametresi rampanın deniz seviyesinden yüksekliği (900 m).
> `irtifa_hesapla`, basınçtan irtifayı bulan ters formül; roketin barometresi de bunu yapıyor."

**`ucus_plani_olustur(hedef_ft=20000, yanma_suresi_s=4.0, motor_performansi=100)`** — satır 156
- Döndürür: plan sözlüğü (ivme, motor sönme hızı, apogee zamanı ve irtifası, paraşüt ve iniş zamanları).
> "Hedef irtifaya ulaşmak için motorun ne kadar ivme vermesi gerektiğini ikinci dereceden denklemden buluyorum.
> Motor performansı 100'den düşükse ivme azalıyor ve roket hedefin altında kalıyor; şartname kontrolünde 'KALDI' görmek için bunu kullanıyorum."

**`gercek_durum(t, plan)`** — satır 184
- Döndürür: `(irtifa, hız, ivme)` demeti.
> "Burada **if / elif / else** zinciri var: rampada mı, motor yanıyor mu, serbest yükseliş mi, birinci paraşüt mü,
> ikinci paraşüt mü, yerde mi. Her aşamada irtifa ve hız farklı formülle hesaplanıyor."

**`pitch_hesapla(t, plan)`** — satır 204
> "Roketin yataydan açısı. Rampada 85 derece. Motor sönünce yatay hız sabit, dikey hız azalıyor; burun hız yönüne dönüyor,
> açıyı `atan2(dikey, yatay)` ile buluyorum. Paraşütte burun aşağı sarkıyor."

**`noktalari_dondur(noktalar, aci_derece, merkez=(0.0, 0.0))`** — satır 223
> "Roket şeklinin köşeleri `(x, y)` **demetlerinden** oluşan bir liste. Bu fonksiyon `for` döngüsüyle her noktayı açı kadar döndürüp yeni bir liste döndürüyor.
> Arayüzdeki yönelim çizimi bunu kullanıyor; döndürmeyi kütüphaneye bırakmadım."

**`ucus_simule_et(hedef_ft=20000, ..., tohum=None)`** — satır 235
- Döndürür: telemetri **listesi**; her eleman bir **sözlük** (sıra, zaman, irtifa, hız, basınç, sıcaklık, ivme, pitch).
> "`while True` döngüsüyle zamanı adım adım ilerletiyorum. İnişten 5 saniye sonra **`break`** ile çıkıyorum.
> Telsizde paket kaybını taklit etmek için rastgele sayı kayıp oranından küçükse **`continue`** ile o örneği listeye eklemiyorum;
> sıra numarası yine de artıyor, böylece kayıp paketi sonra bulabiliyorum. Sensör gürültüsünü `random.gauss` ile ekliyorum.
> `tohum` verilirse her seferinde aynı uçuş çıkıyor."

**`hareketli_ortalama(degerler, pencere=5)`** — satır 274
> "Gürültüyü azaltmak için her değeri son 5 değerin ortalamasıyla değiştiriyor. `for` döngüsünde toplamı tutup en eski değeri çıkarıyorum."

**`olaylari_bul(satirlar, kalkis_esigi_m=20.0, pencere=5, onay_ornegi=5)`** — satır 286
- Döndürür: `{olay adı: (zaman, irtifa)}` sözlüğü.
> "Uçuş olaylarını veriden kendim buluyorum. Kalkış: irtifa 20 metreyi ilk geçtiğinde; bulununca `break`.
> Motor sönmesi: ivmeölçer 0,5 g'nin altına düştüğünde. Apogee için `while` döngüsü kullandım: en yüksek noktayı tutuyorum,
> ardından art arda 5 örnek düşüş görürsem tepe noktasını onaylıyorum; gürültü yüzünden yanlış apogee bulmamak için.
> İkincil paraşütte hız hâlâ yüksekse `continue` ile bir sonraki örneğe geçiyorum."

**`faz_bul(t, olaylar)`** — satır 359 · **`en_yakin_satir(satirlar, t)`** — satır 377
> "`faz_bul` if/elif/else ile bir zamanın hangi fazda olduğunu söylüyor. `en_yakin_satir` sıralı listede istenen zamana en yakın satırı buluyor;
> liste sıralı olduğu için zamanı geçince `break` ile duruyor."

**`kayip_paketleri_bul(satirlar)`** — satır 388
> "Gelen sıra numaralarını bir kümeye koyuyorum, beklenen numaraları başka bir kümeye. **Küme farkı** bana kaybolan paketleri veriyor."

**`ozet_cikar(satirlar, olaylar=None)`** ve **`sartname_kontrol(ozet, olaylar, hedef_ft=20000)`** — satır 397, 420
> "Özet bir sözlük döndürüyor: en yüksek irtifa, hız, ivme, veri hızı, kayıp oranı. Şartname kontrolü
> `(kural, ölçülen, sonuç)` demetlerinden bir liste döndürüyor; sonuç GEÇTİ, KALDI ya da ÖLÇÜLEMEDİ."

**Paketler: `saglama_toplami`, `paket_olustur`, `paket_coz`** — satır 456–497
> "Seri porttan gelen paket bir **karakter dizisi**: `$AKN,...*XX`. `saglama_toplami` her karakterin `ord` değerini XOR'luyor.
> `paket_olustur` alanları `join` ile virgülle birleştiriyor. `paket_coz` tersini yapıyor: `startswith` ile '$' kontrolü,
> `count` ile tek yıldız kontrolü, `split` ile parçalama, sağlama toplamı ve alan sayısı kontrolü. Her hata için ayrı mesaj dönüyor, program çökmüyor."

**CSV: `csv_metni_yaz`, `csv_metni_oku`** — satır 500–545
> "CSV'yi hazır kütüphane kullanmadan kendim okuyorum. Eksik sütunu küme farkıyla buluyorum. Her satırda hücre sayısı ve sayı dönüşümü kontrol ediliyor;
> hatalı satır `continue` ile atlanıyor ve nedeni hata listesine yazılıyor. `gorulen_siralar` kümesiyle tekrar eden satırları yakalıyorum."

### `terminal.py` (kısaca)

> "`giris_yap` fonksiyonu `while` döngüsüyle en fazla 3 kez kullanıcı adı ve şifre soruyor.
> `sayi_sor` doğru sayı girilene kadar `while True` ile soruyor. `main` fonksiyonu menü döngüsü: seçimi **if / elif / else** ile ayırıyorum,
> veri gerektiren seçenekleri `veri_gereken` kümesinde tutuyorum. Tabloları **tabulate** kütüphanesiyle çiziyorum."

### `uygulama.py` (kısaca)

> "Streamlit ile web arayüzü. Streamlit her tıklamada sayfayı baştan çalıştırdığı için veriyi `st.session_state` içinde saklıyorum.
> Giriş yapılmadıysa `st.stop()` ile sayfa giriş ekranında kalıyor. Kenar çubuğunda uçuş ayarları var; girilen değerleri yine `sayi_cevir` ile kontrol ediyorum.
> Grafikleri **matplotlib** ile çiziyorum. Beş sekme var: uçuş paneli, özet ve şartname, grafikler, seri port paketleri, veri yükleme."

---

## 4. Geliştirici notları (video 4. bölüm, okunabilir metin)

> "Değişken ve fonksiyon adlarını Türkçe ve anlamlı seçtim; birimleri adın sonuna ekledim: `irtifa_m`, `hiz_ms`, `basinc_hpa`.
> Sabitler büyük harfle yazıldı. Her fonksiyonun başında ne yaptığını, parametrelerini ve dönüşünü anlatan açıklama var.
> Hesaplar ile arayüzü ayırdım, böylece aynı fonksiyonlar hem terminalde hem web'de kullanılıyor.
> 13 otomatik testim var; hatalı girişler ve kullanıcı girişi dahil.
> Sınırlılıklar: uçuş modeli hava direncini ve rüzgârı ihmal ediyor, yönelim yalnızca pitch, veriler gerçek telsizden değil simülasyondan geliyor,
> şifreler kod içinde sabit. İleride gerçek telsizden seri port ile veri okuma, birden fazla uçuşu karşılaştırma ve harita eklenebilir."
