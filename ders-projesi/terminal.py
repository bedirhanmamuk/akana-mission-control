"""
AKANA Yer İstasyonu — terminal (menü) sürümü
============================================
Yönerge Not 4: program önce geliştirme ortamında çalıştırılır, sonra Streamlit'e taşınır.
Bu dosya o ilk adımdır: input() ile girdi alır, print() ve tabulate ile çıktı verir.
Hesapların tamamı cekirdek.py'deki fonksiyonlarla yapılır.

Çalıştırma:  python terminal.py
"""

import getpass                       # standart kütüphane: şifreyi ekranda göstermeden okur

from tabulate import tabulate        # üçüncü parti kütüphane: tabloları düzgün göstermek için

import cekirdek as ck


def sayi_sor(soru, varsayilan, en_az, en_cok, tam_sayi=False):
    """Kullanıcıdan geçerli bir sayı alana kadar sorar; Enter'a basılırsa varsayılanı kullanır."""
    while True:
        cevap = input(f"{soru} [{varsayilan}]: ").strip()
        if cevap == "":
            return varsayilan
        basarili, deger = ck.sayi_cevir(cevap, en_az, en_cok, tam_sayi)
        if basarili:
            return deger
        print(f"  ! Hatalı giriş: {deger} Tekrar deneyin.")


def menu_yaz():
    print("\n========== AKANA YER İSTASYONU ==========")
    print("1) Uçuş simülasyonu üret")
    print("2) Uçuş özeti ve şartname kontrolü")
    print("3) Uçuş olayları")
    print("4) Telemetri paketlerini göster (seri port çıktısı)")
    print("5) Paket çöz")
    print("6) Veriyi CSV dosyasına kaydet")
    print("7) CSV dosyasından veri yükle")
    print("0) Çıkış")


def simulasyon_menusu(durum):
    """Kullanıcıdan uçuş ayarlarını alır, simülasyonu çalıştırır ve sonucu durum sözlüğüne yazar."""
    hedef = sayi_sor("Hedef irtifa (ft, 10000–30000)", 20000, 10000, 30000, tam_sayi=True)
    yanma = sayi_sor("Motor yanma süresi (s, 1–10)", 4.0, 1, 10)
    performans = sayi_sor("Motor performansı (%, 50–120)", 100, 50, 120)
    hz = sayi_sor("Örnekleme hızı (Hz, 1–20)", 5, 1, 20, tam_sayi=True)
    kayip = sayi_sor("Paket kaybı (%, 0–50)", 2, 0, 50)
    durum["hedef_ft"] = hedef
    durum["satirlar"] = ck.ucus_simule_et(hedef, yanma, hz, 2.0, kayip / 100, performans, tohum=42)
    durum["olaylar"] = ck.olaylari_bul(durum["satirlar"])
    print(f"  ✓ {len(durum['satirlar'])} telemetri örneği üretildi.")


def ozet_goster(durum):
    ozet = ck.ozet_cikar(durum["satirlar"], durum["olaylar"])
    tablo = [
        ("Örnek sayısı", ozet["ornek_sayisi"]),
        ("Kayıp paket", f"{ozet['kayip_paket']} (%{ozet['kayip_orani'] * 100:.1f})"),
        ("Veri hızı", f"{ozet['veri_hizi_hz']:.1f} Hz"),
        ("Apogee", "—" if ozet["apogee_m"] is None else f"{ozet['apogee_m']:.0f} m / {ozet['apogee_m'] / ck.FT_BASINA_M:.0f} ft"),
        ("En yüksek hız", f"{ozet['maks_hiz_ms']:.1f} m/s"),
        ("En yüksek ivme", f"{ozet['maks_ivme_g']:.1f} g"),
        ("En düşük sıcaklık", f"{ozet['min_sicaklik_c']:.1f} °C"),
        ("Uçuş süresi", "—" if ozet["ucus_suresi_s"] is None else f"{ozet['ucus_suresi_s']:.1f} s"),
    ]
    print(tabulate(tablo, headers=("Büyüklük", "Değer"), tablefmt="rounded_outline"))
    kontrol = ck.sartname_kontrol(ozet, durum["olaylar"], durum["hedef_ft"])
    print(tabulate(kontrol, headers=("Şartname kuralı", "Ölçülen", "Sonuç"), tablefmt="rounded_outline"))


def olaylari_goster(durum):
    olaylar = durum["olaylar"]
    tablo = []
    for ad in ck.FAZLAR[1:]:                      # 'Rampa' bir olay değil, atlanır
        if ad in olaylar:
            t, h = olaylar[ad]
            tablo.append((ad, f"T+{t:.1f} s", f"{h:.0f} m"))
        else:
            tablo.append((ad, "algılanmadı", "—"))
    print(tabulate(tablo, headers=("Olay", "Zaman", "İrtifa"), tablefmt="rounded_outline"))


def paketleri_goster(durum):
    adet = sayi_sor("Kaç paket gösterilsin? (1–50)", 10, 1, 50, tam_sayi=True)
    baslangic = sayi_sor(f"Kaçıncı örnekten başlansın? (0–{len(durum['satirlar']) - 1})", 0, 0, len(durum["satirlar"]) - 1, tam_sayi=True)
    for satir in durum["satirlar"][baslangic:baslangic + adet]:
        print(ck.paket_olustur(satir))


def paket_coz_menusu():
    metin = input("Paketi yapıştırın: ")
    basarili, sonuc = ck.paket_coz(metin)
    if basarili:
        print(tabulate(sonuc.items(), headers=("Alan", "Değer"), tablefmt="rounded_outline"))
    else:
        print(f"  ! Paket çözülemedi: {sonuc}")


def csv_kaydet(durum):
    dosya_adi = input("Dosya adı [ucus.csv]: ").strip() or "ucus.csv"
    if not dosya_adi.endswith(".csv"):
        dosya_adi += ".csv"
    try:
        with open(dosya_adi, "w", encoding="utf-8") as dosya:
            dosya.write(ck.csv_metni_yaz(durum["satirlar"]))
        print(f"  ✓ {dosya_adi} kaydedildi.")
    except OSError as hata:
        print(f"  ! Dosya yazılamadı: {hata}")


def csv_yukle(durum):
    dosya_adi = input("Okunacak dosya adı: ").strip()
    try:
        with open(dosya_adi, encoding="utf-8") as dosya:
            metin = dosya.read()
    except (OSError, UnicodeDecodeError) as hata:
        print(f"  ! Dosya okunamadı: {hata}")
        return
    satirlar, hatalar = ck.csv_metni_oku(metin)
    for hata in hatalar[:10]:
        print(f"  ! {hata}")
    if len(hatalar) > 10:
        print(f"  ! ... ve {len(hatalar) - 10} hata daha")
    if not satirlar:
        print("  ! Geçerli satır yok, veri yüklenmedi.")
        return
    durum["satirlar"] = satirlar
    durum["olaylar"] = ck.olaylari_bul(satirlar)
    print(f"  ✓ {len(satirlar)} satır yüklendi.")


def giris_yap():
    """Operatör girişi: en fazla AZAMI_DENEME kez sorar. Başarılıysa (kullanıcı_adı, rol), değilse None döndürür."""
    print("========== AKANA YER İSTASYONU · GİRİŞ ==========")
    yanlis = 0
    while yanlis < ck.AZAMI_DENEME:
        ad = input("Kullanıcı adı: ")
        try:
            sifre = getpass.getpass("Şifre: ")
        except Exception:                       # bazı ortamlarda gizli okuma yapılamaz
            sifre = input("Şifre: ")
        basarili, sonuc = ck.giris_dogrula(ad, sifre)
        if basarili:
            print(f"  ✓ Hoş geldiniz, {ad.strip().lower()} ({sonuc}).")
            return (ad.strip().lower(), sonuc)
        yanlis += 1
        print(f"  ! {sonuc} Kalan deneme: {ck.kalan_deneme(yanlis)}")
    print("  ! Çok fazla hatalı deneme. Program kapatılıyor.")
    return None


def main():
    try:
        oturum = giris_yap()
    except (EOFError, KeyboardInterrupt):
        print("\nGiriş iptal edildi.")
        return
    if oturum is None:
        return
    durum = {"satirlar": [], "olaylar": {}, "hedef_ft": 20000}     # programın verisi tek sözlükte
    veri_gereken = {"2", "3", "4", "6"}                             # küme: veri olmadan çalışmayan seçenekler
    while True:
        menu_yaz()
        try:
            secim = input("Seçiminiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkılıyor.")
            break
        if secim in veri_gereken and not durum["satirlar"]:
            print("  ! Önce 1 ile simülasyon üretin ya da 7 ile CSV yükleyin.")
            continue
        try:
            if secim == "1":
                simulasyon_menusu(durum)
            elif secim == "2":
                ozet_goster(durum)
            elif secim == "3":
                olaylari_goster(durum)
            elif secim == "4":
                paketleri_goster(durum)
            elif secim == "5":
                paket_coz_menusu()
            elif secim == "6":
                csv_kaydet(durum)
            elif secim == "7":
                csv_yukle(durum)
            elif secim == "0":
                print("Güle güle!")
                break
            else:
                print("  ! Geçersiz seçim. 0–7 arasında bir numara yazın.")
        except (EOFError, KeyboardInterrupt):
            print("\n  İşlem iptal edildi, menüye dönülüyor.")


if __name__ == "__main__":
    main()
