"""
AKANA Roket Yer İstasyonu — ders projesi çekirdek fonksiyonları
================================================================
Bu dosyadaki fonksiyonlar programın bütün hesaplarını yapar (yönerge Not 2).
Burada hiçbir üçüncü parti kütüphane yoktur; yalnızca Python'un standart
kütüphanesindeki `math`, `random` ve `hashlib` kullanılır. Arayüz (uygulama.py) ve terminal
sürümü (terminal.py) bu fonksiyonları çağırıp sonuçlarını gösterir.

Veriler tamamen simülasyonla üretilir (mock data); gerçek kişisel bilgi yoktur.
"""

import hashlib
import math
import random

# ---------------------------------------------------------------------------
# 1) SABİTLER — değişkenler ve veri tipleri
# ---------------------------------------------------------------------------
FT_BASINA_M = 0.3048              # float: 1 ft kaç metre
YERCEKIMI = 9.80665               # float: yerçekimi ivmesi (m/s²)
RAMPA_YUKSEKLIGI_M = 900          # int: Aksaray rampasının deniz seviyesinden yüksekliği (yaklaşık)
SURUKLENME_PARASUTU_HIZI = 25.0   # float: birincil paraşütle iniş hızı (m/s)
ANA_PARASUT_HIZI = 6.0            # float: ikincil (ana) paraşütle iniş hızı (m/s)
ANA_PARASUT_IRTIFASI = 500.0      # float: ikincil paraşütün açıldığı irtifa (m)
RAMPA_ACISI = 85.0                # float: rampa açısı (derece, yataydan) — şartname 85°

# Demet (tuple): uçuş fazları değişmez bir sırayla tanımlanır.
FAZLAR = ("Rampa", "Kalkış", "Motor sönmesi", "Apogee", "Birincil paraşüt", "İkincil paraşüt", "İniş")

# Sözlük (dict): TEKNOFEST 2026 A3 kategorisinden ödev için seçilen kurallar.
SARTNAME = {
    "asgari_irtifa_ft": 15000,     # şartnamedeki asgari irtifa
    "hedef_tolerans": 0.15,        # hedef irtifadan en fazla ±%15 sapma
    "ikincil_min_m": 400,          # ikincil paraşüt açılma irtifası alt sınırı
    "ikincil_max_m": 600,          # ikincil paraşüt açılma irtifası üst sınırı
    "asgari_veri_hizi_hz": 5,      # telemetri en az 5 Hz
    "azami_kayip_orani": 0.05,     # takımın kendi hedefi: paket kaybı en fazla %5
}

# Küme (set): CSV dosyasında bulunması zorunlu sütunlar.
ZORUNLU_SUTUNLAR = {"sira", "t", "irtifa_m", "hiz_ms", "basinc_hpa", "sicaklik_c", "ivme_g", "pitch_deg"}
SUTUN_SIRASI = ("sira", "t", "irtifa_m", "hiz_ms", "basinc_hpa", "sicaklik_c", "ivme_g", "pitch_deg")


# ---------------------------------------------------------------------------
# 2) GİRDİ DOĞRULAMA — kullanıcı hatalı bir şey yazarsa program çökmez (Not 1)
# ---------------------------------------------------------------------------
def sayi_cevir(metin, en_az=None, en_cok=None, tam_sayi=False):
    """Kullanıcının yazdığı metni sayıya çevirir.

    Parametreler: metin (str), en_az / en_cok (izin verilen aralık, isteğe bağlı),
    tam_sayi (True ise ondalıklı sayıyı kabul etmez).
    Döndürür: (basarili_mi, deger_veya_hata_mesaji) biçiminde bir demet.
    """
    metin = str(metin).strip().replace(",", ".")      # Türkçe virgüllü yazımı da kabul et: 4,5 -> 4.5
    if metin == "":
        return (False, "Boş bırakılamaz, bir sayı yazın.")
    try:
        deger = float(metin)
    except ValueError:
        return (False, f"'{metin}' bir sayı değil.")
    if math.isnan(deger) or math.isinf(deger):
        return (False, "Geçerli bir sayı yazın.")
    if tam_sayi:
        if deger != int(deger):
            return (False, "Tam sayı olmalı (ör. 5).")
        deger = int(deger)
    if en_az is not None and deger < en_az:
        return (False, f"En az {en_az} olmalı.")
    if en_cok is not None and deger > en_cok:
        return (False, f"En fazla {en_cok} olmalı.")
    return (True, deger)


def yuvarla(deger, basamak=1):
    """round() bazen -0.0 verir; ekranda '-0.0' görünmesin diye 0.0'a çevirir."""
    return round(deger, basamak) + 0.0


# ---------------------------------------------------------------------------
# 2b) KULLANICI GİRİŞİ — operatör hesabıyla oturum açma
#     Şifreler düz metin olarak değil, "tuz + şifre"nin SHA-256 özeti olarak saklanır.
#     Hesaplar örnek (mock) hesaplardır; deneme şifreleri README'de yazılıdır.
# ---------------------------------------------------------------------------
AZAMI_DENEME = 3                  # int: bu kadar yanlış denemeden sonra giriş kilitlenir
KILIT_SURESI_S = 30               # int: web arayüzünde kilit süresi (saniye)

# Sözlük içinde sözlük: kullanıcı adı -> {tuz, şifre özeti, rol}
KULLANICILAR = {
    "operator": {"tuz": "a7f3", "ozet": "bc74afeab9b74ae4f9faba82a26bf8fdbbadaa40e8a8fb3d7e98dd8481f891cb", "rol": "Operatör"},
    "hakem": {"tuz": "c91e", "ozet": "cdf8147255a933461aaf96425dec14cc8cfa16fcd103fcd10d01ed983fc12e3f", "rol": "Hakem"},
}


def sifre_ozeti(sifre, tuz):
    """Şifreyi tuzla birleştirip SHA-256 özetini (64 karakterlik onaltılık metin) döndürür."""
    return hashlib.sha256((tuz + sifre).encode("utf-8")).hexdigest()


def kullanici_adi_kontrol(kullanici_adi):
    """Kullanıcı adının biçimini denetler: 3–20 karakter, yalnızca harf ve rakam.
    Döndürür: (geçerli_mi, temizlenmiş_ad_veya_hata_mesajı)."""
    ad = str(kullanici_adi).strip().lower()
    if ad == "":
        return (False, "Kullanıcı adı boş bırakılamaz.")
    if len(ad) < 3 or len(ad) > 20:
        return (False, "Kullanıcı adı 3–20 karakter olmalı.")
    for karakter in ad:
        if not (karakter.isalnum() and karakter.isascii()):
            return (False, f"Kullanıcı adında '{karakter}' karakteri kullanılamaz (yalnızca harf ve rakam).")
    return (True, ad)


def giris_dogrula(kullanici_adi, sifre, kullanicilar=KULLANICILAR):
    """Kullanıcı adı ve şifreyi kontrol eder.
    Döndürür: (True, rol) ya da (False, hata_mesajı). Güvenlik için yanlış ad ile yanlış şifre aynı mesajı verir."""
    gecerli, ad = kullanici_adi_kontrol(kullanici_adi)
    if not gecerli:
        return (False, ad)
    if str(sifre) == "":
        return (False, "Şifre boş bırakılamaz.")
    hesap = kullanicilar.get(ad)
    if hesap is None or sifre_ozeti(str(sifre), hesap["tuz"]) != hesap["ozet"]:
        return (False, "Kullanıcı adı veya şifre hatalı.")
    return (True, hesap["rol"])


def kalan_deneme(yanlis_sayisi, azami=AZAMI_DENEME):
    """Kaç deneme hakkı kaldığını döndürür (0'ın altına inmez)."""
    return max(0, azami - yanlis_sayisi)


# ---------------------------------------------------------------------------
# 3) FİZİK — standart atmosfer ve uçuş modeli
# ---------------------------------------------------------------------------
def basinc_hesapla(irtifa_m, zemin_m=RAMPA_YUKSEKLIGI_M):
    """Rampaya göre irtifadan hava basıncını (hPa) hesaplar (standart atmosfer)."""
    deniz_seviyesine_gore = irtifa_m + zemin_m
    return 1013.25 * (1 - 2.25577e-5 * deniz_seviyesine_gore) ** 5.25588


def irtifa_hesapla(basinc_hpa, zemin_m=RAMPA_YUKSEKLIGI_M):
    """basinc_hesapla'nın tersi: barometrenin ölçtüğü basınçtan rampaya göre irtifa (m).
    Uçuş bilgisayarındaki barometrik altimetre de bu hesabı yapar."""
    if basinc_hpa <= 0:
        return None
    deniz_seviyesine_gore = (1 - (basinc_hpa / 1013.25) ** (1 / 5.25588)) / 2.25577e-5
    return deniz_seviyesine_gore - zemin_m


def sicaklik_hesapla(irtifa_m, zemin_m=RAMPA_YUKSEKLIGI_M):
    """Standart atmosferde sıcaklık (°C): her 1000 m'de 6,5 °C düşer."""
    return 15 - 0.0065 * (irtifa_m + zemin_m)


def ucus_plani_olustur(hedef_ft=20000, yanma_suresi_s=4.0, motor_performansi=100):
    """Hedef irtifaya ulaşmak için gereken motor ivmesini ve olay zamanlarını hesaplar.
    motor_performansi (%): gerçek motor itkisinin tasarım değerine oranı; 100'den farklıysa roket hedefi kaçırır.

    Model: motor yanarken sabit net ivme, sonra serbest yükseliş (hava direnci ihmal),
    tepe noktasında birincil paraşüt, 500 m'de ikincil paraşüt.
    Döndürür: plan sözlüğü (ivme, sönme hızı, apogee zamanı/irtifası, iniş zamanı...).
    """
    hedef_m = hedef_ft * FT_BASINA_M
    tb = yanma_suresi_s
    # hedef = ½·a·tb² + (a·tb)² / (2g)  ->  a için ikinci dereceden denklem: A·a² + B·a - hedef = 0
    A = tb ** 2 / (2 * YERCEKIMI)
    B = tb ** 2 / 2
    tasarim_ivmesi = (-B + math.sqrt(B ** 2 + 4 * A * hedef_m)) / (2 * A)
    ivme = tasarim_ivmesi * motor_performansi / 100            # gerçekte motorun verdiği ivme
    sonme_hizi = ivme * tb
    sonme_irtifasi = 0.5 * ivme * tb ** 2
    apogee_m = sonme_irtifasi + sonme_hizi ** 2 / (2 * YERCEKIMI)
    apogee_zamani = tb + sonme_hizi / YERCEKIMI
    ana_parasut_zamani = apogee_zamani + max(0.0, apogee_m - ANA_PARASUT_IRTIFASI) / SURUKLENME_PARASUTU_HIZI
    inis_zamani = ana_parasut_zamani + ANA_PARASUT_IRTIFASI / ANA_PARASUT_HIZI
    return {
        "hedef_m": hedef_m, "apogee_m": apogee_m, "ivme": ivme, "yanma_suresi": tb, "sonme_hizi": sonme_hizi,
        "sonme_irtifasi": sonme_irtifasi, "apogee_zamani": apogee_zamani,
        "ana_parasut_zamani": ana_parasut_zamani, "inis_zamani": inis_zamani,
    }


def gercek_durum(t, plan):
    """Plana göre t anındaki gerçek irtifa (m), dikey hız (m/s) ve ivmeölçer okuması (g).
    Döndürür: (irtifa, hiz, ivme_g) demeti."""
    tb = plan["yanma_suresi"]
    if t <= 0:                                        # rampada bekliyor
        return (0.0, 0.0, 1.0)
    elif t <= tb:                                     # motor yanıyor
        return (0.5 * plan["ivme"] * t ** 2, plan["ivme"] * t, plan["ivme"] / YERCEKIMI + 1)
    elif t <= plan["apogee_zamani"]:                  # motor söndü, yükselmeye devam
        u = t - tb
        irtifa = plan["sonme_irtifasi"] + plan["sonme_hizi"] * u - 0.5 * YERCEKIMI * u ** 2
        return (irtifa, plan["sonme_hizi"] - YERCEKIMI * u, 0.0)   # serbest uçuşta ivmeölçer ~0 g okur
    elif t <= plan["ana_parasut_zamani"]:             # birincil paraşütle iniş
        return (plan["apogee_m"] - SURUKLENME_PARASUTU_HIZI * (t - plan["apogee_zamani"]), -SURUKLENME_PARASUTU_HIZI, 1.0)
    elif t <= plan["inis_zamani"]:                    # ikincil paraşütle iniş
        return (ANA_PARASUT_IRTIFASI - ANA_PARASUT_HIZI * (t - plan["ana_parasut_zamani"]), -ANA_PARASUT_HIZI, 1.0)
    else:                                             # yerde
        return (0.0, 0.0, 1.0)


def pitch_hesapla(t, plan):
    """Roketin yataydan açısını (pitch, derece) hesaplar.

    Rampada ve motor yanarken roket rampa açısında (85°) gider. Motor sönünce yatay hız sabit kalır,
    dikey hız yerçekimiyle azalır; burun hız yönüne döner (yerçekimi dönüşü): pitch = atan2(dikey, yatay).
    Tepe noktasında pitch 0'a iner. Paraşütle inerken roket burnu aşağı sarkar ve sallanır.
    """
    if t <= plan["yanma_suresi"]:
        return RAMPA_ACISI
    elif t <= plan["apogee_zamani"]:
        yatay_hiz = plan["sonme_hizi"] * math.cos(math.radians(RAMPA_ACISI))
        _, dikey_hiz, _ = gercek_durum(t, plan)
        return math.degrees(math.atan2(dikey_hiz, yatay_hiz))
    elif t <= plan["inis_zamani"]:
        return -75 + 10 * math.sin(1.3 * t)          # paraşüt altında sarkma ve sallanma
    else:
        return 0.0                                    # yere yatmış


def noktalari_dondur(noktalar, aci_derece, merkez=(0.0, 0.0)):
    """(x, y) demetlerinden oluşan listeyi merkez etrafında saat yönünün tersine döndürür.
    Yönelim çiziminde roket şeklini pitch açısı kadar çevirmek için kullanılır."""
    aci = math.radians(aci_derece)
    cx, cy = merkez
    donmus = []
    for x, y in noktalar:
        dx, dy = x - cx, y - cy
        donmus.append((cx + dx * math.cos(aci) - dy * math.sin(aci), cy + dx * math.sin(aci) + dy * math.cos(aci)))
    return donmus


def ucus_simule_et(hedef_ft=20000, yanma_suresi_s=4.0, ornek_hz=5, gurultu_m=2.0, kayip_orani=0.02, motor_performansi=100, tohum=None):
    """Sahte (mock) telemetri üretir: her örnek bir sözlüktür, hepsi bir listede toplanır.

    Parametreler: hedef irtifa (ft), motor yanma süresi (s), örnekleme hızı (Hz),
    sensör gürültüsü (m), paket kaybı oranı (0–1), motor performansı (%), tohum (aynı sonucu tekrar almak için).
    Döndürür: telemetri satırlarının listesi.
    """
    rastgele = random.Random(tohum)
    plan = ucus_plani_olustur(hedef_ft, yanma_suresi_s, motor_performansi)
    satirlar = []
    sira = 0
    t = -5.0                                          # kalkıştan 5 s önce başla
    adim = 1 / ornek_hz
    while True:
        if t > plan["inis_zamani"] + 5:               # inişten 5 s sonra dur
            break
        irtifa, hiz, ivme = gercek_durum(t, plan)
        sira += 1
        if rastgele.random() < kayip_orani:           # bu paket telsizde kayboldu: sıra numarası atlanır
            t = round(t + adim, 6)
            continue
        olculen_irtifa = irtifa + rastgele.gauss(0, gurultu_m)
        satirlar.append({
            "sira": sira,
            "t": round(t, 2),
            "irtifa_m": yuvarla(olculen_irtifa, 1),
            "hiz_ms": yuvarla(hiz + rastgele.gauss(0, gurultu_m / 2), 1),
            "basinc_hpa": yuvarla(basinc_hesapla(olculen_irtifa), 2),
            "sicaklik_c": yuvarla(sicaklik_hesapla(irtifa) + rastgele.gauss(0, 0.2), 1),
            "ivme_g": yuvarla(ivme + rastgele.gauss(0, 0.05), 2),
            "pitch_deg": yuvarla(pitch_hesapla(t, plan) + rastgele.gauss(0, 0.3), 1),
        })
        t = round(t + adim, 6)
    return satirlar


# ---------------------------------------------------------------------------
# 4) ANALİZ — filtre, olay algılama, özet, şartname
# ---------------------------------------------------------------------------
def hareketli_ortalama(degerler, pencere=5):
    """Gürültüyü azaltmak için her değeri son `pencere` değerin ortalamasıyla değiştirir."""
    sonuc = []
    toplam = 0.0
    for i in range(len(degerler)):
        toplam += degerler[i]
        if i >= pencere:
            toplam -= degerler[i - pencere]
        sonuc.append(toplam / min(i + 1, pencere))
    return sonuc


def olaylari_bul(satirlar, kalkis_esigi_m=20.0, pencere=5, onay_ornegi=5):
    """Telemetriden uçuş olaylarını kendisi bulur (uçuş bilgisayarının verdiği faz kullanılmaz).

    Döndürür: {olay_adı: (zaman_s, irtifa_m)} sözlüğü. Bulunamayan olay sözlükte yer almaz.
    """
    olaylar = {}
    if len(satirlar) < pencere + onay_ornegi:
        return olaylar
    zaman = [s["t"] for s in satirlar]
    irtifa = hareketli_ortalama([s["irtifa_m"] for s in satirlar], pencere)

    # Kalkış: düzgünleştirilmiş irtifa eşiği ilk kez aştığında
    kalkis = None
    for i in range(len(irtifa)):
        if irtifa[i] > kalkis_esigi_m:
            kalkis = i
            break
    if kalkis is None:
        return olaylar                                # roket hiç kalkmamış
    olaylar["Kalkış"] = (zaman[kalkis], irtifa[kalkis])

    # Motor sönmesi: kalkıştan sonra ivmeölçer ilk kez 0,5 g'nin altına düştüğünde
    for i in range(kalkis, len(satirlar)):
        if satirlar[i]["ivme_g"] < 0.5:
            olaylar["Motor sönmesi"] = (zaman[i], irtifa[i])
            break

    # Apogee: en yüksek nokta; ardından art arda `onay_ornegi` kadar düşüş görülünce onaylanır
    tepe = kalkis
    dusus_sayaci = 0
    i = kalkis
    while i < len(irtifa):
        if irtifa[i] > irtifa[tepe]:
            tepe = i
            dusus_sayaci = 0
        else:
            dusus_sayaci += 1
            if dusus_sayaci >= onay_ornegi:
                break
        i += 1
    if dusus_sayaci < onay_ornegi:
        return olaylar                                # veri tepe noktasından önce bitmiş
    olaylar["Apogee"] = (zaman[tepe], irtifa[tepe])

    # Birincil paraşüt: tepeden sonra iniş hızı 15 m/s'yi geçtiğinde (paraşüt yükü taşıyor)
    birincil = None
    for i in range(tepe, len(satirlar)):
        if satirlar[i]["hiz_ms"] <= -15:
            birincil = i
            olaylar["Birincil paraşüt"] = (zaman[i], irtifa[i])
            break
    if birincil is None:
        return olaylar

    # İkincil paraşüt: iniş hızı belirgin biçimde azaldığında (3 örnek üst üste 12 m/s'den yavaş)
    yavas = 0
    for i in range(birincil, len(satirlar)):
        if satirlar[i]["hiz_ms"] < -12:
            yavas = 0
            continue                                  # hâlâ hızlı iniyor, bir sonraki örneğe geç
        yavas += 1
        if yavas == 3:
            olaylar["İkincil paraşüt"] = (zaman[i - 2], irtifa[i - 2])
            break

    # İniş: tepe noktasından sonra irtifa 5 m'nin altına indiğinde
    for i in range(tepe, len(irtifa)):
        if irtifa[i] < 5:
            olaylar["İniş"] = (zaman[i], irtifa[i])
            break
    return olaylar


def faz_bul(t, olaylar):
    """Bir zamanın hangi uçuş fazında olduğunu söyler (if / elif / else)."""
    if "Kalkış" not in olaylar or t < olaylar["Kalkış"][0]:
        return "Rampa"
    elif "İniş" in olaylar and t >= olaylar["İniş"][0]:
        return "İniş"
    elif "İkincil paraşüt" in olaylar and t >= olaylar["İkincil paraşüt"][0]:
        return "İkincil paraşüt"
    elif "Birincil paraşüt" in olaylar and t >= olaylar["Birincil paraşüt"][0]:
        return "Birincil paraşüt"
    elif "Apogee" in olaylar and t >= olaylar["Apogee"][0]:
        return "Apogee"
    elif "Motor sönmesi" in olaylar and t >= olaylar["Motor sönmesi"][0]:
        return "Motor sönmesi"
    else:
        return "Kalkış"


def en_yakin_satir(satirlar, t):
    """Zamana göre sıralı listede t anına en yakın telemetri satırını bulur."""
    en_yakin = None
    for satir in satirlar:
        if en_yakin is None or abs(satir["t"] - t) < abs(en_yakin["t"] - t):
            en_yakin = satir
        if satir["t"] > t:
            break                                     # liste sıralı: daha ileriye bakmaya gerek yok
    return en_yakin


def kayip_paketleri_bul(satirlar):
    """Sıra numaralarındaki boşluklardan kaybolan paketleri bulur (küme farkı)."""
    if not satirlar:
        return []
    gelenler = {s["sira"] for s in satirlar}                      # küme
    beklenenler = set(range(min(gelenler), max(gelenler) + 1))     # küme
    return sorted(beklenenler - gelenler)


def ozet_cikar(satirlar, olaylar=None):
    """Uçuşun özet istatistiklerini bir sözlük olarak döndürür."""
    if olaylar is None:
        olaylar = olaylari_bul(satirlar)
    if not satirlar:
        return {}
    sure = satirlar[-1]["t"] - satirlar[0]["t"]
    kayiplar = kayip_paketleri_bul(satirlar)
    toplam_beklenen = len(satirlar) + len(kayiplar)
    return {
        "ornek_sayisi": len(satirlar),
        "kayip_paket": len(kayiplar),
        "kayip_orani": len(kayiplar) / toplam_beklenen if toplam_beklenen else 0.0,
        "veri_hizi_hz": (toplam_beklenen - 1) / sure if sure > 0 else 0.0,
        "maks_irtifa_m": max(s["irtifa_m"] for s in satirlar),
        "apogee_m": olaylar["Apogee"][1] if "Apogee" in olaylar else None,
        "maks_hiz_ms": max(s["hiz_ms"] for s in satirlar),
        "maks_ivme_g": max(s["ivme_g"] for s in satirlar),
        "min_sicaklik_c": min(s["sicaklik_c"] for s in satirlar),
        "ucus_suresi_s": (olaylar["İniş"][0] - olaylar["Kalkış"][0]) if "İniş" in olaylar and "Kalkış" in olaylar else None,
    }


def sartname_kontrol(ozet, olaylar, hedef_ft=20000):
    """Şartname kurallarını kontrol eder.
    Döndürür: (kural, ölçülen, sonuç) demetlerinden oluşan liste; sonuç 'GEÇTİ', 'KALDI' veya 'ÖLÇÜLEMEDİ'."""
    sonuclar = []
    apogee = ozet.get("apogee_m")

    if apogee is None:
        sonuclar.append(("Asgari irtifa 15 000 ft", "apogee yok", "ÖLÇÜLEMEDİ"))
        sonuclar.append((f"Hedef {hedef_ft:,} ft ±%15".replace(",", " "), "apogee yok", "ÖLÇÜLEMEDİ"))
    else:
        apogee_ft = apogee / FT_BASINA_M
        durum = "GEÇTİ" if apogee_ft >= SARTNAME["asgari_irtifa_ft"] else "KALDI"
        sonuclar.append(("Asgari irtifa 15 000 ft", f"{apogee_ft:,.0f} ft".replace(",", " "), durum))
        sapma = abs(apogee_ft - hedef_ft) / hedef_ft
        durum = "GEÇTİ" if sapma <= SARTNAME["hedef_tolerans"] else "KALDI"
        sonuclar.append((f"Hedef {hedef_ft:,} ft ±%15".replace(",", " "), f"%{sapma * 100:.1f} sapma", durum))

    if "İkincil paraşüt" in olaylar:
        h = olaylar["İkincil paraşüt"][1]
        durum = "GEÇTİ" if SARTNAME["ikincil_min_m"] <= h <= SARTNAME["ikincil_max_m"] else "KALDI"
        sonuclar.append(("İkincil paraşüt 400–600 m", f"{h:.0f} m", durum))
    else:
        sonuclar.append(("İkincil paraşüt 400–600 m", "algılanmadı", "ÖLÇÜLEMEDİ"))

    hz = ozet.get("veri_hizi_hz", 0)
    sonuclar.append(("Veri hızı ≥ 5 Hz", f"{hz:.1f} Hz", "GEÇTİ" if hz >= SARTNAME["asgari_veri_hizi_hz"] - 0.01 else "KALDI"))
    oran = ozet.get("kayip_orani", 0)
    sonuclar.append(("Paket kaybı ≤ %5 (takım hedefi)", f"%{oran * 100:.1f}", "GEÇTİ" if oran <= SARTNAME["azami_kayip_orani"] else "KALDI"))
    return sonuclar


# ---------------------------------------------------------------------------
# 5) TELEMETRİ PAKETLERİ — karakter dizisi işlemleri
#    Biçim (NMEA benzeri):  $AKN,sira,t,irtifa,hiz,basinc,sicaklik,ivme,pitch*XX
#    XX: '$' ile '*' arasındaki karakterlerin XOR toplamı (onaltılık)
# ---------------------------------------------------------------------------
def saglama_toplami(govde):
    """Paket gövdesindeki karakterlerin XOR'unu iki haneli onaltılık metin olarak döndürür."""
    toplam = 0
    for karakter in govde:
        toplam ^= ord(karakter)
    return f"{toplam:02X}"


def paket_olustur(satir):
    """Bir telemetri satırından seri porta yazılacak metin paketini üretir."""
    govde = "AKN," + ",".join(str(satir[ad]) for ad in SUTUN_SIRASI)
    return f"${govde}*{saglama_toplami(govde)}"


def paket_coz(metin):
    """Seri porttan gelen bir metin paketini çözer.
    Döndürür: (True, satir_sozlugu) ya da (False, hata_mesaji)."""
    metin = str(metin).strip()
    if not metin:
        return (False, "Paket boş.")
    if not metin.startswith("$"):
        return (False, "Paket '$' ile başlamalı.")
    if metin.count("*") != 1:
        return (False, "Pakette tek bir '*' olmalı (sağlama toplamı ayracı).")
    govde, gelen_toplam = metin[1:].split("*")
    if saglama_toplami(govde) != gelen_toplam.upper():
        return (False, f"Sağlama toplamı tutmuyor (gelen {gelen_toplam}, hesaplanan {saglama_toplami(govde)}). Paket bozuk.")
    parcalar = govde.split(",")
    if parcalar[0] != "AKN":
        return (False, f"Bilinmeyen paket türü: {parcalar[0]}")
    if len(parcalar) != len(SUTUN_SIRASI) + 1:
        return (False, f"{len(SUTUN_SIRASI)} alan bekleniyordu, {len(parcalar) - 1} alan geldi.")
    satir = {}
    for ad, deger in zip(SUTUN_SIRASI, parcalar[1:]):
        basarili, sayi = sayi_cevir(deger, tam_sayi=(ad == "sira"))
        if not basarili:
            return (False, f"'{ad}' alanı hatalı: {sayi}")
        satir[ad] = sayi
    return (True, satir)


# ---------------------------------------------------------------------------
# 6) CSV OKUMA / YAZMA — kendi ayrıştırıcımız
# ---------------------------------------------------------------------------
def csv_metni_yaz(satirlar):
    """Telemetri listesini CSV metnine çevirir."""
    satir_metinleri = [",".join(SUTUN_SIRASI)]
    for s in satirlar:
        satir_metinleri.append(",".join(str(s[ad]) for ad in SUTUN_SIRASI))
    return "\n".join(satir_metinleri) + "\n"


def csv_metni_oku(metin):
    """CSV metnini okur; hatalı satırları atlayıp nedenini kaydeder.
    Döndürür: (satirlar_listesi, hatalar_listesi)."""
    hatalar = []
    satirlar = []
    satir_listesi = [x for x in str(metin).replace("\r", "").split("\n") if x.strip() != ""]
    if not satir_listesi:
        return ([], ["Dosya boş."])
    basliklar = [b.strip() for b in satir_listesi[0].split(",")]
    eksik = ZORUNLU_SUTUNLAR - set(basliklar)                     # küme farkı: hangi sütunlar yok?
    if eksik:
        return ([], [f"Eksik sütun(lar): {', '.join(sorted(eksik))}"])
    gorulen_siralar = set()
    for no, satir_metni in enumerate(satir_listesi[1:], start=2):
        hucreler = [h.strip() for h in satir_metni.split(",")]
        if len(hucreler) != len(basliklar):
            hatalar.append(f"{no}. satır: {len(basliklar)} hücre bekleniyordu, {len(hucreler)} var.")
            continue
        kayit = {}
        hatali = False
        for ad, hucre in zip(basliklar, hucreler):
            if ad not in ZORUNLU_SUTUNLAR:
                continue                                          # fazladan sütunlar yok sayılır
            basarili, deger = sayi_cevir(hucre, tam_sayi=(ad == "sira"))
            if not basarili:
                hatalar.append(f"{no}. satır, '{ad}': {deger}")
                hatali = True
                break
            kayit[ad] = deger
        if hatali:
            continue
        if kayit["sira"] in gorulen_siralar:
            hatalar.append(f"{no}. satır: {kayit['sira']} sıra numarası tekrar ediyor, atlandı.")
            continue
        gorulen_siralar.add(kayit["sira"])
        satirlar.append(kayit)
    satirlar.sort(key=lambda s: s["t"])                           # zamana göre sırala
    return (satirlar, hatalar)
