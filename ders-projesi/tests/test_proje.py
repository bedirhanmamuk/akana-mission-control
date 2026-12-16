"""Otomatik testler: python -m pytest -q
Çekirdek fonksiyonların doğru sonuç verdiğini ve hatalı girişlerde programın çökmediğini sınar."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cekirdek as ck  # noqa: E402

PROJE = Path(__file__).resolve().parent.parent


def test_sayi_cevir():
    assert ck.sayi_cevir("4,5", 1, 10) == (True, 4.5)
    assert ck.sayi_cevir("", 1, 10)[0] is False
    assert ck.sayi_cevir("abc")[0] is False
    assert ck.sayi_cevir("nan")[0] is False
    assert ck.sayi_cevir("3.5", tam_sayi=True)[0] is False
    assert ck.sayi_cevir("50000", 10000, 30000)[0] is False


def test_basinc_irtifa_tersi():
    for h in (0, 1000, 6096):
        assert abs(ck.irtifa_hesapla(ck.basinc_hesapla(h)) - h) < 0.01


def test_simulasyon_hedefe_ulasir_ve_olaylar_bulunur():
    satirlar = ck.ucus_simule_et(20000, 4.0, tohum=1)
    olaylar = ck.olaylari_bul(satirlar)
    assert set(olaylar) == set(ck.FAZLAR[1:])
    apogee_ft = olaylar["Apogee"][1] / ck.FT_BASINA_M
    assert abs(apogee_ft - 20000) < 100
    assert 400 <= olaylar["İkincil paraşüt"][1] <= 600


def test_dusuk_motor_performansi_sartnameden_kalir():
    satirlar = ck.ucus_simule_et(20000, 4.0, motor_performansi=80, tohum=1)
    olaylar = ck.olaylari_bul(satirlar)
    sonuc = {k: d for k, _, d in ck.sartname_kontrol(ck.ozet_cikar(satirlar, olaylar), olaylar, 20000)}
    assert sonuc["Asgari irtifa 15 000 ft"] == "KALDI"


def test_kayip_paketler_bulunur():
    satirlar = [{"sira": i, "t": i / 5} for i in (1, 2, 4, 5, 8)]
    assert ck.kayip_paketleri_bul(satirlar) == [3, 6, 7]


def test_paket_gidis_donus_ve_bozuk_paketler():
    satir = ck.ucus_simule_et(tohum=2)[50]
    basarili, cozulen = ck.paket_coz(ck.paket_olustur(satir))
    assert basarili and cozulen == satir
    for bozuk in ("", "merhaba", "$AKN,1,2", "$AKN*00", ck.paket_olustur(satir)[:-1] + "Z"):
        assert ck.paket_coz(bozuk)[0] is False


def test_csv_gidis_donus_ve_hatali_satirlar():
    satirlar = ck.ucus_simule_et(tohum=3)[:20]
    metin = ck.csv_metni_yaz(satirlar)
    okunan, hatalar = ck.csv_metni_oku(metin + "99,x,1,2,3,4,5\n1,0,0,0,0,0,0\n1,2\n")
    assert okunan == satirlar and len(hatalar) == 3
    assert ck.csv_metni_oku("a,b\n1,2")[0] == []
    assert ck.csv_metni_oku("")[1] == ["Dosya boş."]


def test_kalkmayan_roket_cokmez():
    satirlar = [{"sira": i, "t": i / 5, "irtifa_m": 0.0, "hiz_ms": 0.0, "basinc_hpa": 910.0, "sicaklik_c": 9.0, "ivme_g": 1.0} for i in range(50)]
    olaylar = ck.olaylari_bul(satirlar)
    assert olaylar == {}
    kontrol = ck.sartname_kontrol(ck.ozet_cikar(satirlar, olaylar), olaylar)
    assert kontrol[0][2] == "ÖLÇÜLEMEDİ"
    assert ck.faz_bul(3.0, olaylar) == "Rampa"


def test_streamlit_uygulamasi_hatali_girdide_cokmez():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(PROJE / "uygulama.py"), default_timeout=60).run()
    assert not at.exception
    girdi = {t.label: t for t in at.text_input}       # etiketle bul: sıraya bağımlı olmasın
    dugme = {b.label: b for b in at.button}
    girdi["Hedef irtifa (ft)"].input("abc")
    dugme["Simülasyonu çalıştır"].click().run()
    assert not at.exception
    assert any("bir sayı değil" in e.value for e in at.error)
    paket = next(t for t in at.text_input if t.label.startswith("Bir paket"))
    paket.input("bozuk paket").run()
    assert not at.exception
    assert any("Paket çözülemedi" in e.value for e in at.error)
    next(b for b in at.button if "Baştan başlat" in b.label).click().run()
    assert not at.exception


def test_pitch_ve_dondurme():
    plan = ck.ucus_plani_olustur()
    assert ck.pitch_hesapla(-1, plan) == ck.RAMPA_ACISI                 # rampada 85°
    assert 0 < ck.pitch_hesapla(plan["apogee_zamani"] - 5, plan) < 85    # yükselişte burun yatıyor
    assert abs(ck.pitch_hesapla(plan["apogee_zamani"], plan)) < 1        # tepede yatay
    assert ck.pitch_hesapla(plan["apogee_zamani"] + 20, plan) < -60      # paraşüt altında burun aşağı
    (x, y), = ck.noktalari_dondur([(1.0, 0.0)], 90)
    assert abs(x) < 1e-9 and abs(y - 1) < 1e-9
