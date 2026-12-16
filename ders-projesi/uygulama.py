"""
AKANA Yer İstasyonu — Streamlit web arayüzü
==========================================
Çalıştırma:  streamlit run uygulama.py

Bu dosya yalnızca arayüzü kurar. Bütün hesaplar cekirdek.py'deki fonksiyonlarla yapılır;
streamlit (web arayüzü) ve matplotlib (grafik) üçüncü parti kütüphane olarak yalnızca
görselleştirme için kullanılır (yönerge Not 2 ve Not 4).
"""

import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                     # pencere açmadan grafik çiz (sunucuda çalışır)
import matplotlib.pyplot as plt
import streamlit as st

import cekirdek as ck

# --- Renkler (sözlük): roket mavi, görev/uyarı turuncu, marka mor ---
RENK = {"roket": "#1f6feb", "turuncu": "#e07a12", "mor": "#7c4ddb", "yesil": "#14915a", "kirmizi": "#d23c3c", "gri": "#6c7d96"}

GORSELLER = Path(__file__).resolve().parent / "gorseller"            # logo dosyalarının klasörü
LOGO = str(GORSELLER / "akana_logo.png")
st.set_page_config(page_title="AKANA Yer İstasyonu", page_icon=str(GORSELLER / "akana_ikon.png"), layout="wide")


# ---------------------------------------------------------------------------
# Durum (session_state): sayfa her etkileşimde baştan çalışır, veri burada saklanır
# ---------------------------------------------------------------------------
VARSAYILAN_AYAR = {"hedef_ft": 20000, "yanma": 4.0, "performans": 100, "hz": 5, "gurultu": 2.0, "kayip": 2.0, "tohum": 42}


def simulasyonu_calistir(ayar):
    """Ayarlara göre simülasyonu çalıştırır, sonuçları oturum durumuna yazar."""
    satirlar = ck.ucus_simule_et(ayar["hedef_ft"], ayar["yanma"], ayar["hz"], ayar["gurultu"],
                                 ayar["kayip"] / 100, ayar["performans"], ayar["tohum"])
    st.session_state.satirlar = satirlar
    st.session_state.olaylar = ck.olaylari_bul(satirlar)
    st.session_state.ayar = dict(ayar)
    st.session_state.kaynak = "Simülasyon"


def bastan_baslat():
    """Tüm uçuş verisini silip varsayılan ayarlarla yeniden başlar (oturum açık kalır)."""
    korunacaklar = {"kullanici", "rol"}                       # küme: silinmeyecek anahtarlar
    for anahtar in list(st.session_state.keys()):
        if anahtar not in korunacaklar:
            del st.session_state[anahtar]
    simulasyonu_calistir(VARSAYILAN_AYAR)


def cikis_yap():
    for anahtar in list(st.session_state.keys()):
        del st.session_state[anahtar]


# ---------------------------------------------------------------------------
# Kullanıcı girişi: oturum açılmadan sayfanın geri kalanı gösterilmez
# ---------------------------------------------------------------------------
def giris_ekrani():
    st.session_state.setdefault("yanlis_deneme", 0)
    st.session_state.setdefault("kilit_bitis", 0.0)
    _, orta, _ = st.columns([1, 1.6, 1])
    with orta:
        logo_sutunu, baslik_sutunu = st.columns([1, 6], vertical_alignment="center")
        logo_sutunu.image(LOGO, width=56)
        baslik_sutunu.markdown("## AKANA Yer İstasyonu")
        st.markdown("#### Operatör girişi")
        kalan_kilit = st.session_state.kilit_bitis - time.time()
        if kalan_kilit > 0:
            st.error(f"Çok fazla hatalı deneme. {math.ceil(kalan_kilit)} saniye sonra tekrar deneyin.")
            st.button("Yenile")
            return
        with st.form("giris"):
            ad = st.text_input("Kullanıcı adı")
            sifre = st.text_input("Şifre", type="password")
            gonder = st.form_submit_button("Giriş yap", type="primary", use_container_width=True)
        if gonder:
            basarili, sonuc = ck.giris_dogrula(ad, sifre)
            if basarili:
                st.session_state.kullanici = ad.strip().lower()
                st.session_state.rol = sonuc
                st.session_state.yanlis_deneme = 0
                st.rerun()
            else:
                st.session_state.yanlis_deneme += 1
                kalan = ck.kalan_deneme(st.session_state.yanlis_deneme)
                if kalan == 0:
                    st.session_state.kilit_bitis = time.time() + ck.KILIT_SURESI_S
                    st.session_state.yanlis_deneme = 0
                    st.error(f"{sonuc} Giriş {ck.KILIT_SURESI_S} saniye kilitlendi.")
                else:
                    st.error(f"{sonuc} Kalan deneme: {kalan}")
        st.caption("Deneme hesabı (örnek veri): operator / akana2026")


if "kullanici" not in st.session_state:
    giris_ekrani()
    st.stop()                                                   # giriş yapılmadıysa sayfa burada biter

if "satirlar" not in st.session_state:
    simulasyonu_calistir(VARSAYILAN_AYAR)


# ---------------------------------------------------------------------------
# Kenar çubuğu: uçuş ayarları (kullanıcı girdisi + doğrulama)
# ---------------------------------------------------------------------------
with st.sidebar:
    logo_sutunu, baslik_sutunu = st.columns([1, 3], vertical_alignment="center")
    logo_sutunu.image(LOGO, width=48)
    baslik_sutunu.markdown("### AKANA\nYer İstasyonu · A3")
    st.caption("Veriler simülasyonla üretilir (mock data); gerçek uçuş verisi değildir.")
    st.markdown(f"👤 **{st.session_state.kullanici}** · {st.session_state.rol}")
    st.button("Çıkış yap", on_click=cikis_yap)
    ayar = st.session_state.ayar
    with st.form("ayarlar"):
        st.markdown("#### Uçuş ayarları")
        hedef_metin = st.text_input("Hedef irtifa (ft)", str(ayar["hedef_ft"]), help="10 000 – 30 000 ft")
        yanma_metin = st.text_input("Motor yanma süresi (s)", str(ayar["yanma"]), help="1 – 10 s")
        performans = st.slider("Motor performansı (%)", 50, 120, int(ayar["performans"]),
                               help="100'den farklıysa roket hedef irtifayı kaçırır")
        hz = st.select_slider("Örnekleme hızı (Hz)", options=[1, 2, 5, 10, 20], value=ayar["hz"])
        gurultu = st.slider("Sensör gürültüsü (m)", 0.0, 10.0, float(ayar["gurultu"]), 0.5)
        kayip = st.slider("Paket kaybı (%)", 0.0, 30.0, float(ayar["kayip"]), 0.5)
        tohum_metin = st.text_input("Tohum (boş = her seferinde farklı)", str(ayar["tohum"]))
        calistir = st.form_submit_button("Simülasyonu çalıştır", type="primary", use_container_width=True)

    if calistir:
        hatalar = []                                                  # liste: tüm hataları birlikte göster
        ok1, hedef = ck.sayi_cevir(hedef_metin, 10000, 30000, tam_sayi=True)
        ok2, yanma = ck.sayi_cevir(yanma_metin, 1, 10)
        if not ok1:
            hatalar.append(f"Hedef irtifa: {hedef}")
        if not ok2:
            hatalar.append(f"Yanma süresi: {yanma}")
        tohum = None
        if tohum_metin.strip() != "":
            ok3, tohum = ck.sayi_cevir(tohum_metin, 0, 10 ** 9, tam_sayi=True)
            if not ok3:
                hatalar.append(f"Tohum: {tohum}")
        if hatalar:
            for hata in hatalar:
                st.error(hata)
        else:
            simulasyonu_calistir({"hedef_ft": hedef, "yanma": yanma, "performans": performans, "hz": hz,
                                  "gurultu": gurultu, "kayip": kayip, "tohum": tohum})
            st.success("Simülasyon tamamlandı.")

    st.button("↺ Baştan başlat", on_click=bastan_baslat, use_container_width=True,
              help="Tüm veriyi silip varsayılan uçuşla yeniden başlar")


satirlar = st.session_state.satirlar
olaylar = st.session_state.olaylar
hedef_ft = st.session_state.ayar["hedef_ft"]
ozet = ck.ozet_cikar(satirlar, olaylar)


# ---------------------------------------------------------------------------
# Grafik yardımcıları (matplotlib)
# ---------------------------------------------------------------------------
def olay_cizgileri(eksen, olaylar):
    """Grafiğe olay zamanlarını kesikli dikey çizgi olarak ekler.
    Birbirine çok yakın olayların (ör. apogee ve birincil paraşüt) yazıları üst üste binmesin diye birleştirilir."""
    sol, sag = eksen.get_xlim()
    esik = (sag - sol) * 0.03
    gruplar = []                                          # [[zaman, "ad1 / ad2"], ...]
    for ad, (t, _) in sorted(olaylar.items(), key=lambda x: x[1][0]):
        eksen.axvline(t, color=RENK["gri"], linestyle=":", linewidth=1)
        if gruplar and t - gruplar[-1][0] < esik:
            gruplar[-1][1] += " / " + ad
        else:
            gruplar.append([t, ad])
    for t, yazi in gruplar:
        eksen.text(t, eksen.get_ylim()[1], " " + yazi, rotation=90, va="top", fontsize=8, color=RENK["gri"])


def irtifa_grafigi(satirlar, olaylar, hedef_ft, secili_t=None):
    zaman = [s["t"] for s in satirlar]
    irtifa = [s["irtifa_m"] for s in satirlar]
    hedef_m = hedef_ft * ck.FT_BASINA_M
    sekil, eksen = plt.subplots(figsize=(10, 4))
    eksen.axhspan(hedef_m * 0.85, hedef_m * 1.15, color=RENK["yesil"], alpha=0.08, label="Hedef ±%15")
    eksen.axhline(15000 * ck.FT_BASINA_M, color=RENK["kirmizi"], linestyle="--", linewidth=1, label="Asgari 15 000 ft")
    eksen.plot(zaman, irtifa, color=RENK["roket"], linewidth=1.6, label="İrtifa (barometre)")
    eksen.plot(zaman, ck.hareketli_ortalama(irtifa, 5), color=RENK["mor"], linewidth=1, alpha=0.8, label="Hareketli ortalama")
    eksen.set_xlabel("Zaman (s)")
    eksen.set_ylabel("İrtifa (m)")
    eksen.set_ylim(bottom=-100, top=max(max(irtifa), hedef_m * 1.15) * 1.25)   # üstte olay yazılarına yer kalsın
    olay_cizgileri(eksen, olaylar)
    if secili_t is not None:
        eksen.axvline(secili_t, color=RENK["turuncu"], linewidth=1.5)
    eksen.grid(alpha=0.25)
    eksen.legend(loc="upper right", fontsize=8)
    sekil.tight_layout()
    return sekil


# Roketin yan görünüş şekli (x: gövde ekseni, burun +x yönünde), birim: m — demetlerden oluşan liste
ROKET_SEKLI = [(1.6, 0.0), (1.2, 0.12), (-1.0, 0.12), (-1.35, 0.35), (-1.35, 0.12), (-1.45, 0.12),
               (-1.45, -0.12), (-1.35, -0.12), (-1.35, -0.35), (-1.0, -0.12), (1.2, -0.12)]


def yonelim_cizimi(pitch_derece, faz):
    """Roketi pitch açısıyla döndürülmüş olarak yandan çizer (dönüşü cekirdek.noktalari_dondur yapar)."""
    sekil, eksen = plt.subplots(figsize=(3.2, 3.2))
    eksen.axhline(0, color=RENK["gri"], linewidth=1, linestyle="--")                 # ufuk çizgisi
    eksen.axvline(0, color=RENK["gri"], linewidth=0.6, linestyle=":")                 # dikey referans
    donmus = ck.noktalari_dondur(ROKET_SEKLI, pitch_derece)
    eksen.fill([x for x, _ in donmus], [y for _, y in donmus], color="#d8dde6", edgecolor="#221a3a", linewidth=1.5)
    burun_x, burun_y = donmus[0]
    eksen.annotate("", xy=(burun_x * 1.25, burun_y * 1.25), xytext=(burun_x, burun_y),
                   arrowprops={"arrowstyle": "->", "color": RENK["roket"], "linewidth": 1.5})
    # pitch yayı: ufuktan burun yönüne
    adim = 1 if pitch_derece >= 0 else -1
    yay = [(0.7 * math.cos(math.radians(a)), 0.7 * math.sin(math.radians(a))) for a in range(0, int(pitch_derece) + adim, adim)]
    if len(yay) > 1:
        eksen.plot([x for x, _ in yay], [y for _, y in yay], color=RENK["turuncu"], linewidth=1.5)
    eksen.text(0.05, 0.93, f"Pitch {pitch_derece:.1f}°", transform=eksen.transAxes, fontsize=11, fontweight="bold", color=RENK["turuncu"])
    eksen.text(0.05, 0.85, faz, transform=eksen.transAxes, fontsize=9, color=RENK["gri"])
    eksen.set_xlim(-2, 2)
    eksen.set_ylim(-2, 2)
    eksen.set_aspect("equal")
    eksen.axis("off")
    eksen.set_title("Yönelim (yan görünüş)", fontsize=10)
    sekil.tight_layout()
    return sekil


def basit_grafik(satirlar, alan, baslik, birim, renk):
    sekil, eksen = plt.subplots(figsize=(6, 3))
    eksen.plot([s["t"] for s in satirlar], [s[alan] for s in satirlar], color=renk, linewidth=1.2)
    eksen.set_title(baslik, fontsize=10)
    eksen.set_xlabel("Zaman (s)")
    eksen.set_ylabel(birim)
    eksen.grid(alpha=0.25)
    sekil.tight_layout()
    return sekil


def atmosfer_grafigi(satirlar):
    sekil, eksen = plt.subplots(figsize=(6, 3))
    eksen.scatter([s["sicaklik_c"] for s in satirlar], [s["irtifa_m"] for s in satirlar], s=3, color=RENK["turuncu"])
    eksen.set_title("Atmosfer profili: sıcaklık – irtifa", fontsize=10)
    eksen.set_xlabel("Sıcaklık (°C)")
    eksen.set_ylabel("İrtifa (m)")
    eksen.grid(alpha=0.25)
    sekil.tight_layout()
    return sekil


# ---------------------------------------------------------------------------
# Sayfa
# ---------------------------------------------------------------------------
logo_sutunu, baslik_sutunu = st.columns([1, 14], vertical_alignment="center")
logo_sutunu.image(LOGO, width=60)
baslik_sutunu.title("AKANA Yer İstasyonu")
st.caption(f"Kaynak: {st.session_state.kaynak} · {len(satirlar)} örnek · TEKNOFEST 2026 A3 Yüksek İrtifa")

sekme_panel, sekme_sartname, sekme_grafik, sekme_paket, sekme_veri = st.tabs(
    ["Uçuş paneli", "Özet ve şartname", "Grafikler", "Seri port / paketler", "Veri yükle / indir"])

with sekme_panel:
    t_ilk, t_son = float(satirlar[0]["t"]), float(satirlar[-1]["t"])
    varsayilan_t = olaylar["Apogee"][0] if "Apogee" in olaylar else t_son
    secili_t = st.slider("Uçuş zamanı (s) — kaydırarak uçuşu baştan sona izleyin", t_ilk, t_son, float(varsayilan_t), 0.2)
    satir = ck.en_yakin_satir(satirlar, secili_t)
    faz = ck.faz_bul(satir["t"], olaylar)
    st.markdown(f"#### Faz: :blue[{faz}]  ·  T{'+' if satir['t'] >= 0 else '−'}{abs(satir['t']):.1f} s")
    k2, k3, k4, k5, k6, k7 = st.columns(6)
    # birimler başlıkta: dar ekranda değerler kesilmesin
    k2.metric("İrtifa (m)", f"{satir['irtifa_m']:,.0f}".replace(",", " "), f"{satir['irtifa_m'] / ck.FT_BASINA_M:,.0f} ft".replace(",", " "), delta_color="off")
    k3.metric("Dikey hız (m/s)", f"{satir['hiz_ms']:.1f}")
    k4.metric("Basınç (hPa)", f"{satir['basinc_hpa']:.1f}")
    k5.metric("Sıcaklık (°C)", f"{satir['sicaklik_c']:.1f}")
    k6.metric("İvme (g)", f"{satir['ivme_g']:.2f}")
    k7.metric("Pitch (°)", f"{satir['pitch_deg']:.1f}")
    grafik_sutunu, yonelim_sutunu = st.columns([3, 1])
    grafik_sutunu.pyplot(irtifa_grafigi(satirlar, olaylar, hedef_ft, satir["t"]))
    yonelim_sutunu.pyplot(yonelim_cizimi(satir["pitch_deg"], faz))
    st.markdown("##### Uçuş fazları")
    faz_sutunlari = st.columns(len(ck.FAZLAR))
    gecilen = True
    for i, ad in enumerate(ck.FAZLAR):
        if ad == faz:
            faz_sutunlari[i].markdown(f"🔵 **{ad}**")
            gecilen = False
        elif gecilen:
            faz_sutunlari[i].markdown(f"✅ {ad}")
        else:
            faz_sutunlari[i].markdown(f"⚪ {ad}")

with sekme_sartname:
    sol, sag = st.columns([1, 1])
    with sol:
        st.markdown("#### Uçuş özeti")
        apogee = ozet["apogee_m"]
        st.table({
            "Büyüklük": ["Apogee", "En yüksek hız", "En yüksek ivme", "En düşük sıcaklık", "Uçuş süresi", "Veri hızı", "Kayıp paket"],
            "Değer": [
                "—" if apogee is None else f"{apogee:.0f} m ({apogee / ck.FT_BASINA_M:.0f} ft)",
                f"{ozet['maks_hiz_ms']:.1f} m/s", f"{ozet['maks_ivme_g']:.1f} g", f"{ozet['min_sicaklik_c']:.1f} °C",
                "—" if ozet["ucus_suresi_s"] is None else f"{ozet['ucus_suresi_s']:.1f} s",
                f"{ozet['veri_hizi_hz']:.1f} Hz", f"{ozet['kayip_paket']} (%{ozet['kayip_orani'] * 100:.1f})",
            ],
        })
        st.markdown("#### Olaylar (telemetriden algılandı)")
        st.table({
            "Olay": [ad for ad in ck.FAZLAR[1:]],
            "Zaman": [f"T+{olaylar[ad][0]:.1f} s" if ad in olaylar else "algılanmadı" for ad in ck.FAZLAR[1:]],
            "İrtifa": [f"{olaylar[ad][1]:.0f} m" if ad in olaylar else "—" for ad in ck.FAZLAR[1:]],
        })
    with sag:
        st.markdown("#### Şartname kontrolü (TEKNOFEST 2026 · A3)")
        for kural, olcum, sonuc in ck.sartname_kontrol(ozet, olaylar, hedef_ft):
            if sonuc == "GEÇTİ":
                st.success(f"**{kural}** — {olcum} ✓")
            elif sonuc == "KALDI":
                st.error(f"**{kural}** — {olcum} ✗")
            else:
                st.warning(f"**{kural}** — {olcum}")
        st.caption("Resmî irtifa hakem altimetresinden okunur; bu kontrol ekibin kendi takibi içindir.")

with sekme_grafik:
    g1, g2 = st.columns(2)
    g1.pyplot(basit_grafik(satirlar, "hiz_ms", "Dikey hız", "m/s", RENK["roket"]))
    g2.pyplot(basit_grafik(satirlar, "ivme_g", "İvmeölçer", "g", RENK["mor"]))
    g3, g4 = st.columns(2)
    g3.pyplot(basit_grafik(satirlar, "basinc_hpa", "Basınç", "hPa", RENK["yesil"]))
    g4.pyplot(atmosfer_grafigi(satirlar))
    g5, _ = st.columns(2)
    g5.pyplot(basit_grafik(satirlar, "pitch_deg", "Yönelim (pitch, yataydan)", "derece", RENK["turuncu"]))
    plt.close("all")

with sekme_paket:
    st.markdown("#### Seri port çıktısı")
    st.caption("Her paket: `$AKN,sıra,t,irtifa,hız,basınç,sıcaklık,ivme,pitch*XX` — XX sağlama toplamıdır.")
    adet = st.number_input("Gösterilecek paket sayısı", 1, 200, 20)
    baslangic = st.number_input("Başlangıç örneği", 0, len(satirlar) - 1, 0)
    st.code("\n".join(ck.paket_olustur(s) for s in satirlar[int(baslangic):int(baslangic) + int(adet)]), language="text")
    kayiplar = ck.kayip_paketleri_bul(satirlar)
    st.info(f"Sıra numaralarına göre kaybolan paket: {len(kayiplar)}" + (f" (ilk 15: {kayiplar[:15]})" if kayiplar else ""))

    st.markdown("#### Paket çözücü")
    ornek = ck.paket_olustur(satirlar[min(100, len(satirlar) - 1)])
    paket_metni = st.text_input("Bir paket yapıştırın (bozuk paket deneyin: bir rakamı değiştirin)", ornek)
    basarili, sonuc = ck.paket_coz(paket_metni)
    if basarili:
        st.success("Paket geçerli.")
        st.json(sonuc)
    else:
        st.error(f"Paket çözülemedi: {sonuc}")

with sekme_veri:
    st.markdown("#### Veriyi indir")
    st.download_button("CSV olarak indir", ck.csv_metni_yaz(satirlar), file_name="akana_ucus.csv", mime="text/csv")
    st.markdown("#### Veri yükle")
    st.caption(f"Gerekli sütunlar: {', '.join(ck.SUTUN_SIRASI)}")
    dosya = st.file_uploader("CSV dosyası seçin", type=["csv"])
    if dosya is not None:
        try:
            metin = dosya.getvalue().decode("utf-8")
        except UnicodeDecodeError:
            st.error("Dosya UTF-8 metin değil; CSV olarak kaydedip tekrar deneyin.")
        else:
            yeni_satirlar, hatalar = ck.csv_metni_oku(metin)
            for hata in hatalar[:10]:
                st.warning(hata)
            if len(hatalar) > 10:
                st.warning(f"... ve {len(hatalar) - 10} hata daha")
            if len(yeni_satirlar) < 10:
                st.error("Yeterli geçerli satır yok (en az 10 gerekli); veri yüklenmedi.")
            elif st.button(f"{len(yeni_satirlar)} satırı yükle"):
                st.session_state.satirlar = yeni_satirlar
                st.session_state.olaylar = ck.olaylari_bul(yeni_satirlar)
                st.session_state.kaynak = f"CSV: {dosya.name}"
                st.rerun()
