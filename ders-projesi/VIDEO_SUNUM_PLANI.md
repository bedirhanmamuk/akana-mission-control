# Video Sunum Planı (en fazla 10 dakika)

Kurallar (yönerge Not 5): **ekran kaydı ve kamera birlikte açık**, en fazla **10 dakika**,
YouTube'a **Liste dışı (unlisted)** yükle, LMS'ye bağlantıyı koymadan önce **gizli pencerede açıp çalıştığını kontrol et**.

Hazırlık: `streamlit run uygulama.py` açık bir tarayıcı sekmesi, `python terminal.py` açık bir terminal,
VS Code'da `cekirdek.py`, `terminal.py`, `uygulama.py` sekmeleri. Kayıt öncesi bir kez "Baştan başlat"a bas.

| Süre | Bölüm (yönergedeki sırayla) | Ne gösterilir / ne söylenir |
|---|---|---|
| 0:00–0:30 | **Tanıtım** | "Ben [ad soyad], [bölüm] öğrencisiyim. Hocamızın onayıyla serbest konu olarak roket yer istasyonu projesini seçtim." |
| 0:30–1:30 | **1. Amaç ve mantık** | TEKNOFEST roket takımındaki rolün. Yer istasyonu nedir: roketten gelen telemetriyi gösterir, uçuş olaylarını bulur, kuralları kontrol eder. Programın akışı: *ayarlar → simülasyon (veri üretme) → olay algılama → özet/şartname → grafik/paket/CSV*. Verilerin simülasyon (mock) olduğunu söyle. |
| 1:30–4:00 | **2. Programın çalışması** | Web arayüzü: kenar çubuğundan hedef irtifa ve motor performansı → *Simülasyonu çalıştır*. **Uçuş paneli**: zaman kaydırıcısıyla kalkıştan inişe kadar kaydır; faz, değerler ve sağdaki roket yönelim çizimi değişiyor (rampada 85°, tepede yatay, paraşütte burun aşağı). **Özet ve şartname**: motor performansını %80 yap → "Asgari irtifa KALDI" çıkıyor. **Grafikler**. **Seri port**: paketler; kayıp paket sayısı. **CSV indir**. |
| | *Hatalı giriş gösterimi* (zorunlu) | (0) **Kullanıcı girişi:** önce yanlış şifre (`operator` / `1234`) → "Kullanıcı adı veya şifre hatalı. Kalan deneme: 2"; boş kullanıcı adı → "boş bırakılamaz"; sonra `operator` / `akana2026` ile gir. (İstersen 3 kez yanlış girip 30 sn kilidi göster.) (1) Hedef irtifaya `abc` yaz → "bir sayı değil" uyarısı, program çökmüyor. (2) `50000` yaz → "En fazla 30000". (3) Paket çözücüde paketin bir rakamını değiştir → "Sağlama toplamı tutmuyor". (4) *Veri yükle/indir* sekmesinde `ornek_veri/hatali_ucus.csv` yükle → 3 hatalı satırın nedeni listelenir, geçerli satırlar yüklenir; `ornek_veri/eksik_sutun.csv` yükle → "Eksik sütun" uyarısı, veri yüklenmez. (5) Terminalde menüye `9` ve harf yaz → "Geçersiz seçim". |
| 4:00–8:30 | **3. Kod açıklaması** | Aşağıdaki sırayla, her fonksiyon için **ne yapar / parametreleri / ne döndürür**. |
| 8:30–9:45 | **4. Geliştirici notları** | Aşağıdaki maddeler. |
| 9:45–10:00 | Kapanış | Teşekkür. |

## 3. Kod açıklaması — anlatım sırası

**`cekirdek.py`** (hesapların hepsi burada, kütüphane yok)

1. **Sabitler (satır 18–41)** — veri tipleri: `float` (FT_BASINA_M, YERCEKIMI), `int` (RAMPA_YUKSEKLIGI_M).
   `FAZLAR` **demet**: fazların sırası değişmemeli. `SARTNAME` **sözlük**: kural adı → sınır.
   `ZORUNLU_SUTUNLAR` **küme**: CSV'de olması gereken sütunlar; küme farkıyla eksikler bulunur.
2. **Kullanıcı girişi** — `KULLANICILAR` sözlük içinde sözlük (ad → tuz, şifre özeti, rol); şifre düz metin değil, SHA-256 özeti.
   `kullanici_adi_kontrol(kullanici_adi)` → `(geçerli, ad/hata)`: `for` ile her karakter `isalnum()` kontrolü.
   `giris_dogrula(kullanici_adi, sifre, kullanicilar=KULLANICILAR)` → `(True, rol)` veya `(False, hata)`; varsayılan parametre.
   `kalan_deneme(yanlis_sayisi, azami=AZAMI_DENEME)` → kalan hak. Terminalde `giris_yap()`: `while` ile en fazla 3 deneme.
3. **`sayi_cevir(metin, en_az=None, en_cok=None, tam_sayi=False)`** → `(başarılı, değer veya hata)` demeti.
   `try/except ValueError` ile harf yazılınca çökmez; `if` ile aralık kontrolü. Bütün kullanıcı girdileri buradan geçer.
4. **`basinc_hesapla` / `irtifa_hesapla` / `sicaklik_hesapla`** — standart atmosfer formülü; `zemin_m` varsayılan parametre.
5. **`ucus_plani_olustur(hedef_ft=20000, yanma_suresi_s=4.0, motor_performansi=100)`** → plan sözlüğü.
   Hedef irtifaya ulaşmak için gereken ivme ikinci dereceden denklemden bulunur.
6. **`gercek_durum(t, plan)`** → `(irtifa, hız, ivme)`. **if/elif/else** zinciri uçuşun 6 aşamasını ayırır.
   **`pitch_hesapla(t, plan)`** → yataydan açı: rampada 85°, motor sönünce `atan2(dikey hız, yatay hız)` (burun hız yönüne döner), paraşütte burun aşağı.
   **`noktalari_dondur(noktalar, aci_derece, merkez=(0.0, 0.0))`** → `(x, y)` **demetlerinden** oluşan roket şeklini döndürür; arayüzdeki yönelim çizimi bunu kullanır.
7. **`ucus_simule_et(...)`** → telemetri **listesi** (her eleman bir **sözlük**). `while True` döngüsü,
   inişten sonra **`break`**; paket kaybı olunca **`continue`** ile o örnek listeye eklenmez.
8. **`hareketli_ortalama(degerler, pencere=5)`** → liste; `for` döngüsüyle gürültü azaltılır.
9. **`olaylari_bul(satirlar, ...)`** → olaylar sözlüğü. Her olay için ayrı `for` + `break`;
   apogee'de `while` ile "art arda 5 örnek düşüş" onayı; ikincil paraşütte `continue`.
10. **`faz_bul(t, olaylar)`** → faz adı (if/elif/else). **`en_yakin_satir`** → sıralı listede `break` ile erken çıkış.
11. **`kayip_paketleri_bul`** → **küme farkı** `beklenenler - gelenler`.
12. **`ozet_cikar`** → özet sözlüğü; **`sartname_kontrol`** → `(kural, ölçülen, sonuç)` demetlerinin listesi.
13. **Paketler**: `saglama_toplami` (her karakterin `ord` değeri XOR), `paket_olustur` (`join`, f-string),
    `paket_coz` (`startswith`, `count`, `split`, `upper`; 6 hata durumu için ayrı mesaj).
14. **CSV**: `csv_metni_yaz`, `csv_metni_oku` (hatalı satırı `continue` ile atlar, `gorulen_siralar` kümesiyle tekrarı yakalar).

**`terminal.py`** — `sayi_sor`: `while True` + `input()`, doğru girilene kadar sorar. `main`: menü döngüsü,
`if/elif/else` ile seçim, `veri_gereken` kümesi, `try/except EOFError/KeyboardInterrupt`. Kütüphane: **tabulate**.

**`uygulama.py`** — `st.session_state` (sayfa her tıklamada baştan çalıştığı için veri burada saklanır),
kenar çubuğundaki form ve doğrulama, 5 sekme. Kütüphaneler: **streamlit** (arayüz), **matplotlib** (grafikler).
Vurgu: arayüz yalnızca `cekirdek.py`'deki fonksiyonları çağırıyor; fonksiyonlar `return` ile yazıldığı için
terminalden web'e geçiş kolay oldu (Not 4).

## 4. Geliştirici notları — söylenecekler

- **Adlandırma:** Türkçe ve anlamlı adlar (`ucus_simule_et`, `kayip_paketleri_bul`); birimler adın sonunda (`_m`, `_s`, `_hpa`, `_ft`).
  Sabitler BÜYÜK harf. Fonksiyonlar fiil, veriler isim.
- **Yapı:** hesap (`cekirdek.py`) ile arayüz (`terminal.py`, `uygulama.py`) ayrı; aynı fonksiyonlar iki arayüzde de kullanılıyor.
- **Yorumlar:** her fonksiyonda ne yaptığı, parametreleri ve dönüşü yazan açıklama metni (docstring) var.
- **Hata yönetimi:** kullanıcıdan gelen her şey `sayi_cevir` / `paket_coz` / `csv_metni_oku` içinden geçiyor; hata mesajı döndürülüyor, istisna fırlatılmıyor.
- **Testler:** `tests/test_proje.py` 13 test (kullanıcı girişi ve kilit dâhil); hatalı girdiler ve kalkmayan roket gibi uç durumlar dâhil.
- **Sınırlılıklar:** hava direnci ve rüzgâr yok; olay eşikleri simülasyona göre ayarlı; veri gerçek telsizden değil.
- **Geliştirme:** pyserial ile gerçek alıcıdan okuma, birden fazla uçuşu karşılaştırma, harita ile iz gösterimi.

## Teslim öncesi kontrol listesi

- [x] Serbest konu için öğretim elemanından onay alındı
- [ ] Video ≤ 10 dakika, kamera ve ekran kaydı birlikte açık
- [ ] Başta ad, soyad, bölüm ve seçilen proje söylendi
- [ ] En az bir hatalı giriş gösterildi
- [ ] Her fonksiyonun parametresi ve dönüşü anlatıldı
- [ ] YouTube'da "Liste dışı"; bağlantı gizli pencerede açılıyor
- [ ] Bağlantı LMS'ye son tarihten önce yüklendi
