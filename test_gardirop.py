"""Akilli Gardirop sistem testleri (T1-T43).  Calistirma: python test_gardirop.py
Testler gecici klasorde calisir; gercek kayit dosyaniza dokunmaz, internet istemez."""
import os
import random
import tempfile
import threading
import time
import unittest
from unittest import mock

import arayuz
import gardirop
import hava_servisi
import sayfa
import veri_yapilari

import web

g = arayuz
SOGUK, SICAK = g.HAVA_SOGUK, g.HAVA_SICAK


def api_yaniti(derece):
    yanit = mock.MagicMock()
    yanit.json.return_value = {"current": {"temperature_2m": derece}}
    return yanit


class Temel(unittest.TestCase):
    derece = -3.0

    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.yamala(gardirop, "KAYIT_DOSYASI", os.path.join(klasor.name, "k.json"))
        self.istek = self.yamala(hava_servisi.requests, "get", mock.MagicMock(return_value=api_yaniti(self.derece)))
        self.onay = self.yamala(g.messagebox, "askyesno", mock.MagicMock(return_value=True))
        self.uyari = self.yamala(g.messagebox, "showwarning", mock.MagicMock())
        hava_servisi._HAVA_ONBELLEK.update(sicaklik=None, zaman=0.0, bayat=False)

    def yamala(self, hedef, ad, deger):
        yama = mock.patch.object(hedef, ad, deger)
        yama.start()
        self.addCleanup(yama.stop)
        return deger

    def uygulama(self):
        return g.GardiropUygulamasi()

    def ekle(self, u, ad, mevsim="kis", tur="ust"):
        u.parca_girdisi.delete(0, "end")
        u.parca_girdisi.insert(0, ad)
        u.mevsim_degiskeni.set(mevsim)
        u.tur_degiskeni.set(tur)
        u.parca_ekle_olayi()

    def yaz_ve_calistir(self, u, ad, islem):
        u.parca_girdisi.delete(0, "end")
        u.parca_girdisi.insert(0, ad)
        islem()

    def onerilen(self, u):
        u.kombinleri_goster()
        return u.sonuc_alani.get("1.0", "end")

    def yenile(self, u):
        u.hava_yenile()

    def agac(self, u):
        return g.agaci_sozluge_cevir(u.agac_koku)


class Oneri(Temel):
    def test_T01_yazlik_sogukta_onerilmez(self):
        u = self.uygulama()
        self.ekle(u, "Cicekli Elbise", "yaz")
        self.assertNotIn("Cicekli Elbise", self.onerilen(u))

    def test_T02_yazlik_sicakta_onerilir(self):
        self.istek.return_value = api_yaniti(25.0)
        u = self.uygulama()
        self.ekle(u, "Cicekli Elbise", "yaz")
        self.assertIn("Cicekli Elbise", self.onerilen(u))

    def test_T03_alternatif_basina_en_fazla_dort(self):
        metin = self.onerilen(self.uygulama())
        satirlar = [s for s in metin.splitlines() if s.startswith("  ")]
        self.assertEqual(len(satirlar), 8)

    def test_T04_celiskili_secimde_hayir(self):
        self.onay.return_value = False
        u = self.uygulama()
        onceki = self.agac(u)
        self.ekle(u, "Etek", "kis", "alt")
        self.onay.assert_called_once()
        self.assertEqual(self.agac(u), onceki)

    def test_T05_silme_ve_geri_alma(self):
        u = self.uygulama()
        onceki = self.agac(u)
        self.yaz_ve_calistir(u, "kot pantolon", u.parca_cikar_olayi)
        self.assertNotEqual(self.agac(u), onceki)
        u.son_islemi_geri_al()
        self.assertEqual(self.agac(u), onceki)

    def test_T06_yikamadaki_onerilmez(self):
        u = self.uygulama()
        self.yaz_ve_calistir(u, "Deri Bot", u.yikama_kuyruguna_ekle)
        self.assertNotIn("Ayakkabı: Deri Bot", self.onerilen(u))

    def test_T07_tekrar_ve_olmayan_parca(self):
        u = self.uygulama()
        for ad in ("Deri Bot", "deri bot", "Yok Boyle"):
            self.yaz_ve_calistir(u, ad, u.yikama_kuyruguna_ekle)
        self.assertEqual(u.yikama_kuyrugu.listele(), ["Deri Bot"])

    def test_T08_fifo(self):
        u = self.uygulama()
        for ad in ("Deri Bot", "Kot Pantolon"):
            self.yaz_ve_calistir(u, ad, u.yikama_kuyruguna_ekle)
        u.yikama_kuyrugundan_cikar()
        self.assertEqual(u.yikama_kuyrugu.listele(), ["Kot Pantolon"])

    def test_T09_merge_sort_alfabetik(self):
        self.assertEqual(g.merge_sort_sirala(["Şapka", "Atlet", "İclik"]), ["Atlet", "İclik", "Şapka"])

    def test_T10_oneri_bir_saniyeden_kisa(self):
        u = self.uygulama()
        t0 = time.perf_counter()
        self.onerilen(u)
        self.assertLess(time.perf_counter() - t0, 1.0)


class Hava(Temel):
    def test_T11_hava_alinamazsa_uyari(self):
        self.istek.side_effect = hava_servisi.requests.ConnectionError()
        self.assertIn("alınamadı", self.uygulama().sicaklik_degiskeni.get())

    def test_T14_yenile_aktif_dali_gunceller(self):
        u = self.uygulama()
        self.istek.return_value = api_yaniti(25.0)
        self.yenile(u)
        self.assertEqual(u.aktif_hava_ve_ortam()[0], SICAK)

    def test_T20_ttl(self):
        g.hava_sicakligini_getir()
        g.hava_sicakligini_getir()
        self.assertEqual(self.istek.call_count, 1)
        g.hava_sicakligini_getir(zorla=True)
        hava_servisi._HAVA_ONBELLEK["zaman"] -= g.HAVA_ONBELLEK_TTL_SN + 1
        g.hava_sicakligini_getir()
        self.assertEqual(self.istek.call_count, 3)

    def test_T24_eski_deger_uyarili_gosterilir(self):
        u = self.uygulama()
        self.istek.side_effect = hava_servisi.requests.ConnectionError()
        self.yenile(u)
        self.assertIn("bağlantı yok", u.sicaklik_degiskeni.get())

    def test_T25_bozuk_api_yaniti(self):
        for govde in ({"current": None}, {"current": {"temperature_2m": None}}, []):
            self.istek.return_value.json.return_value = govde
            self.assertEqual(g.hava_sicakligini_getir(zorla=True), (None, False))


class Kalicilik(Temel):
    def test_T12_yeniden_acilista_korunur(self):
        u = self.uygulama()
        self.ekle(u, "Yeni Kazak")
        self.yaz_ve_calistir(u, "Deri Bot", u.yikama_kuyruguna_ekle)
        v = self.uygulama()
        self.assertEqual(self.agac(v), self.agac(u))
        self.assertEqual(v.yikama_kuyrugu.listele(), ["Deri Bot"])

    def test_T13_bozuk_kayit(self):
        u = self.uygulama()
        self.ekle(u, "Bir Kazak")
        self.ekle(u, "Iki Kazak")
        with open(gardirop.KAYIT_DOSYASI, "w") as f:
            f.write("{bozuk")
        self.assertIn("yedekten", self.uygulama().baslangic_mesaji)
        for dosya in (gardirop.KAYIT_DOSYASI, gardirop.KAYIT_DOSYASI + ".yedek"):
            with open(dosya, "w") as f:
                f.write("[]")
        self.assertIn("varsayılan", self.uygulama().baslangic_mesaji)
        self.yamala(gardirop, "KAYIT_DOSYASI", "/olmayan_klasor/k.json")
        v = self.uygulama()
        self.ekle(v, "Uc Kazak")
        self.ekle(v, "Dort Kazak")
        self.uyari.assert_called_once()

    def test_T26_yeniden_acilista_cift_kayit_yok(self):
        u = self.uygulama()
        self.ekle(u, "Gomlek", "ikisi")
        self.assertEqual(self.uygulama().gardirop_liste.count("Gomlek"), 1)

    def test_T27_bos_eksik_ve_tekrarli_giris(self):
        u = self.uygulama()
        onceki = self.agac(u)
        self.ekle(u, "   ")
        self.ekle(u, "Kazak", mevsim="yok")
        self.ekle(u, "Kazak", tur="yok")
        self.ekle(u, "KOT PANTOLON", tur="alt")
        self.assertEqual(self.agac(u), onceki)


class Yapilar(Temel):
    def test_T15_atif_satiri(self):
        self.assertIn(g.ATIF_BAGLANTISI, sayfa.SAYFA)
        self.assertIn("Weather data by Open-Meteo.com", sayfa.SAYFA)

    def test_T16_deque_ve_geri_alma_siniri(self):
        self.assertIsInstance(g.IslemKuyrugu()._kuyruk, g.deque)
        yigin = g.IslemYigini()
        for i in range(60):
            yigin.ekle(i)
        self.assertEqual(len(yigin._yigin), 50)

    def test_T17_tek_kaynak_ve_sabitler(self):
        self.assertFalse(hasattr(self.uygulama(), "yikanacaklar_listesi"))
        self.assertEqual((SOGUK, SICAK), ("Soguk_Hava", "Sicak_Hava"))

    def test_T18_lru(self):
        c = g.LRUKombinOnbellegi(2)
        c.koy("a", 1), c.koy("b", 2), c.get("a"), c.koy("c", 3)
        self.assertIsNone(c.get("b"))
        c.koy("a", 4)
        self.assertEqual(len(c._veri), 2)
        self.assertEqual((c.isabet, c.iska), (1, 1))

    def test_T19_miss_sonra_hit(self):
        u = self.uygulama()
        self.assertIn("DFS Miss", self.onerilen(u))
        self.assertIn("LRU Hit", self.onerilen(u))
        surum = u.agac_surumu
        self.ekle(u, "Yeni Kazak")
        self.assertGreater(u.agac_surumu, surum)
        self.assertIn("DFS Miss", self.onerilen(u))
        u.ortam_degiskeni.set("Spor")
        u.grup_seceneklerini_guncelle()
        self.assertIn("DFS Miss", self.onerilen(u))

    def test_T21_normalizasyon(self):
        self.assertEqual(g.metni_normalize_et("ŞIĞİÜÖÇ"), "sigiuoc")
        for i in range(5000):
            g.metni_normalize_et(f"ad{i}")
        self.assertLessEqual(len(veri_yapilari._NORMALIZE_ONBELLEK), 4096)

    def test_T22_uc_siralama_ayni_sonuc(self):
        for _ in range(200):
            liste = ["".join(random.choices("abcşıi", k=4)) for _ in range(15)]
            beklenen = sorted(map(g.metni_normalize_et, liste))
            for fn in (g.merge_sort_sirala, g.insertion_sort_normalize, g.selection_sort_normalize):
                self.assertEqual(list(map(g.metni_normalize_et, fn(liste))), beklenen)
        u = self.uygulama()
        onceki = list(u.gardirop_liste)
        u.parcalari_sirala_olayi()
        self.assertIn("[Kiyas]", u.sonuc_alani.get("1.0", "end"))
        u.son_islemi_geri_al()
        self.assertEqual(u.gardirop_liste, onceki)

    def test_T23_karsilastirma_sayisi(self):
        sayac = [0]

        class Olculen(str):
            def __lt__(s, o):
                sayac[0] += 1
                return str.__lt__(s, o)

            def __le__(s, o):
                sayac[0] += 1
                return str.__le__(s, o)

            def __gt__(s, o):
                sayac[0] += 1
                return str.__gt__(s, o)

        self.yamala(veri_yapilari, "metni_normalize_et", Olculen)

        def say(fn, liste):
            sayac[0] = 0
            fn(liste)
            return sayac[0]

        kucuk = [f"{i:04d}" for i in range(256)]
        buyuk = [f"{i:04d}" for i in range(512)]
        oran = lambda fn, a, b: say(fn, b) / say(fn, a)
        self.assertAlmostEqual(oran(g.selection_sort_normalize, kucuk, buyuk), 4, delta=0.2)
        self.assertAlmostEqual(oran(g.insertion_sort_normalize, kucuk, buyuk), 2, delta=0.2)
        self.assertAlmostEqual(oran(g.insertion_sort_normalize, kucuk[::-1], buyuk[::-1]), 4, delta=0.2)
        self.assertAlmostEqual(oran(g.merge_sort_sirala, kucuk, buyuk), 2, delta=0.4)


class Yeni(Temel):
    def test_T28_sicaklik_kademeleri(self):
        self.assertEqual([g.sicaklik_kademesi(d) for d in (-5, 5, 18, 30)],
                         ["çok soğuk", "serin", "ılık", "sıcak"])

    def test_T29_secileni_temizle(self):
        u = self.uygulama()
        for ad in ("Deri Bot", "Kot Pantolon"):
            self.yaz_ve_calistir(u, ad, u.yikama_kuyruguna_ekle)
        self.yaz_ve_calistir(u, "kot pantolon", u.secileni_temizle)
        self.assertEqual(u.yikama_kuyrugu.listele(), ["Deri Bot"])

    def test_T30_giyilen_geri_planda_ve_kalici(self):
        u = self.uygulama()
        self.yaz_ve_calistir(u, "Deri Bot", u.giydim)
        self.assertEqual(g.oncelik_sirasi(["Deri Bot", "Babet"], u.giyim_gecmisi)[0], "Babet")
        self.assertEqual(self.uygulama().giyim_gecmisi, u.giyim_gecmisi)
        u.son_islemi_geri_al()
        self.assertEqual(u.giyim_gecmisi, {})

    def test_T31_aksesuar_onerisi(self):
        self.assertIn("Atkı", self.onerilen(self.uygulama()))


class Web(Temel):
    def web(self):
        import web
        self.yamala(web.arayuz, "messagebox", web.arayuz.messagebox)
        return web.WebGardirop()

    def test_T32_web_ekle_ve_geri_al(self):
        w = self.web()
        d = w.islem({"komut": "ekle", "ad": "Yeni Kazak", "mevsim": "kis", "tur": "ust"})
        self.assertIn(["Yeni Kazak", "Üst giyim"], d["dolaplar"][0]["parcalar"])
        d = w.islem({"komut": "geri"})
        self.assertNotIn(["Yeni Kazak", "Üst giyim"], d["dolaplar"][0]["parcalar"])

    def test_T44_hava_istegi_sunucuyu_bekletmez(self):
        serbest = threading.Event()

        def yavas(*_a, **_k):
            serbest.wait(5)
            return api_yaniti(25.0)

        self.istek.side_effect = yavas
        basla = time.monotonic()
        w = self.web()
        d = w.islem({"komut": "sec"})
        self.assertLess(time.monotonic() - basla, 1)
        self.assertTrue(d["hava_bekliyor"])
        serbest.set()
        w._hava_is_parcacigi.join(5)
        d = w.islem({"komut": "durum"})
        self.assertFalse(d["hava_bekliyor"])
        self.assertIn("25.0", d["hava"])

    def test_T45_form_alanlarinin_erisilebilir_adi_var(self):
        for kimlik in ("ortam", "grup", "mevsim", "tur", "ad"):
            self.assertRegex(sayfa.SAYFA, f'id="{kimlik}" aria-label=')

    def test_T46_gecersiz_alan_tipleri_sunucuyu_dusurmez(self):
        d = self.web().islem({"komut": ["oner"], "ad": 5, "mevsim": {}, "grup": []})
        self.assertIn("dolaplar", d)

    def test_T33_web_celiskide_onay_ister(self):
        w = self.web()
        istek = {"komut": "ekle", "ad": "Etek", "mevsim": "kis", "tur": "alt"}
        self.assertTrue(w.islem(istek)["soru"])
        self.assertNotIn("Etek", w.gardirop_liste)
        w.islem(dict(istek, onay=True))
        self.assertIn("Etek", w.gardirop_liste)


class GelismisYapilar(Temel):
    def test_T34_cift_yonlu_bagli_liste(self):
        dll = veri_yapilari.CiftYonluBagliListe()
        a = dll.sona_ekle("a", 1)
        b = dll.sona_ekle("b", 2)
        dll.sona_ekle("c", 3)
        self.assertEqual(len(dll), 3)
        dll.sona_tasi(a)
        self.assertEqual([k for k, _ in dll.listele()], ["b", "c", "a"])
        self.assertEqual(dll.bastan_cikar().anahtar, "b")
        dll.sil(b)  # zaten cikmis dugum guvenle yoksayilir
        c = dll.bas
        dll.sil(c)
        self.assertEqual([k for k, _ in dll.listele()], ["a"])

    def test_T35_hash_tablosu_cakisma_ve_rehash(self):
        ht = veri_yapilari.HashTablosu(baslangic_kapasite=4, max_yuk_faktoru=0.75)
        for i in range(25):
            ht[f"anahtar_{i}"] = i
        self.assertEqual(len(ht), 25)
        self.assertGreater(ht.yeniden_boyutlandirma_sayisi, 0)
        self.assertEqual(ht["anahtar_12"], 12)
        ht["anahtar_12"] = 999
        self.assertEqual(ht["anahtar_12"], 999)
        self.assertEqual(len(ht), 25)
        self.assertEqual(ht.pop("anahtar_12"), 999)
        self.assertNotIn("anahtar_12", ht)

    def test_T36_lru_kendi_hash_ve_dll_ile(self):
        c = veri_yapilari.LRUKombinOnbellegi(3)
        self.assertIsInstance(c._veri, veri_yapilari.HashTablosu)
        self.assertIsInstance(c._liste, veri_yapilari.CiftYonluBagliListe)
        k1 = (1, SOGUK, "Okul", frozenset(["deri bot"]))
        k2 = (1, SOGUK, "Spor", frozenset())
        k3 = (1, SICAK, "Okul", frozenset())
        k4 = (1, SICAK, "Spor", frozenset())
        c.koy(k1, "r1")
        c.koy(k2, "r2")
        c.koy(k3, "r3")
        self.assertEqual(c.get(k1), "r1")  # k1 en yeni oldu
        c.koy(k4, "r4")                     # k2 atilmali
        self.assertIsNone(c.get(k2))
        self.assertEqual(len(c._veri), 3)
        self.assertEqual(c.hash_istatistik()["eleman"], 3)

    def test_T37_normalize_onbellek_lru_tahliye(self):
        veri_yapilari._NORMALIZE_ONBELLEK.clear()
        for i in range(4096):
            veri_yapilari.metni_normalize_et(f"k_{i}")
        # k_0'a eriserek en yeni yap
        veri_yapilari.metni_normalize_et("k_0")
        veri_yapilari.metni_normalize_et("k_yeni")
        self.assertIn("k_0", veri_yapilari._NORMALIZE_ONBELLEK)
        self.assertNotIn("k_1", veri_yapilari._NORMALIZE_ONBELLEK)
        self.assertLessEqual(len(veri_yapilari._NORMALIZE_ONBELLEK), 4096)

    def test_T38_hollanda_bayragi_bolumleme(self):
        parcalar = ["A", "B", "C", "D", "E", "F"]
        gecmis = {"a": 1, "b": 4, "d": 2, "e": 5}
        sonuc = gardirop.hollanda_bayragi_giyim_bolumle(parcalar, gecmis)
        self.assertEqual(set(sonuc["az"]), {"C", "F"})
        self.assertEqual(set(sonuc["normal"]), {"A", "D"})
        self.assertEqual(set(sonuc["cok"]), {"B", "E"})
        self.assertEqual(len(sonuc["az"]) + len(sonuc["normal"]) + len(sonuc["cok"]), 6)

    def test_T39_bloom_filtresi(self):
        kok = gardirop.gardirop_agacini_olustur()
        bf = gardirop.bloom_filtresi_kur(kok)
        # Hic yanlis negatif olmamali
        for ad in gardirop.benzersiz_adlar(gardirop.tum_parcalari_topla(kok)):
            self.assertTrue(bf.olabilir_mi(ad))
        # Teorik FP orani makul dusuk seviyede olmali
        self.assertLess(bf.tahmini_yanlis_pozitif_orani(), 0.05)

    def test_T40_huffman_kayipsiz(self):
        kok = gardirop.gardirop_agacini_olustur()
        rapor = gardirop.huffman_kayit_raporu(kok, ["Deri Bot"], {"deri bot": 1})
        self.assertTrue(rapor["kayipsiz_dogrulandi"])
        self.assertGreater(rapor["oran_yuzde"], 0)
        self.assertLess(rapor["sikistirilmis_bayt"], rapor["orijinal_bayt"])
        self.assertEqual(veri_yapilari.huffman_coz(**{
            k: v for k, v in veri_yapilari.huffman_sikistir("aaaa").items()
            if k in ("bit_metni", "kod_tablosu")
        }), "aaaa")

    def test_T41_uyum_grafi_bfs(self):
        kok = gardirop.gardirop_agacini_olustur()
        graf = gardirop.uyum_grafini_olustur(kok)
        istat = graf.istatistik()
        self.assertEqual(istat["dugum"], 32)
        self.assertGreater(istat["kenar"], 20)
        sonuclar = graf.bfs_uyumlu_bul("Kot Pantolon", min_skor=6, max_derinlik=2)
        adlar = [s[0] for s in sonuclar]
        self.assertIn("Kalin Sisirme Mont", adlar)
        self.assertIn("Bilekli Sneaker", adlar)

    def test_T42_arama_maliyeti_ve_giyim_temizligi(self):
        u = self.uygulama()
        rapor = gardirop.arama_maliyeti_kiyasla(
            u.agac_koku, u.parca_indeksi, u.gardirop_liste, "Deri Bot"
        )
        self.assertTrue(rapor["bulundu"])
        adimlar = {s["yontem"]: s["adim"] for s in rapor["sonuclar"]}
        self.assertEqual(adimlar["Hash Index O(1)"], 1)
        self.assertLessEqual(adimlar["Binary Search O(log n)"], adimlar["Full Tree Scan O(n)"])

        # Giyim gecmisi silinen parca icin temizlenmeli, Undo geri getirmeli, Redo tekrar silmeli
        self.yaz_ve_calistir(u, "Kot Pantolon", u.giydim)
        self.assertIn("kot pantolon", u.giyim_gecmisi)
        self.yaz_ve_calistir(u, "Kot Pantolon", u.parca_cikar_olayi)
        self.assertNotIn("kot pantolon", u.giyim_gecmisi)
        u.son_islemi_geri_al()
        self.assertIn("kot pantolon", u.giyim_gecmisi)
        u.son_islemi_ileri_al()
        self.assertNotIn("kot pantolon", u.giyim_gecmisi)

    def test_T43_web_redo_graf_ve_lab(self):
        import web
        self.yamala(web.arayuz, "messagebox", web.arayuz.messagebox)
        w = web.WebGardirop()
        w.islem({"komut": "ekle", "ad": "Yeni Kazak", "mevsim": "kis", "tur": "ust"})
        self.assertIn("Yeni Kazak", w.gardirop_liste)
        w.islem({"komut": "geri"})
        self.assertNotIn("Yeni Kazak", w.gardirop_liste)
        w.islem({"komut": "ileri"})
        self.assertIn("Yeni Kazak", w.gardirop_liste)

        u_res = w.islem({"komut": "uyumlu", "ad": "Kot Pantolon"})
        self.assertIn("UYUMLU PARÇALAR", u_res["metin"])

        for komut in ("lab_sirala", "lab_arama", "lab_hollanda", "lab_bloom", "lab_hash", "lab_huffman"):
            d = w.islem({"komut": komut, "ad": "Deri Bot"})
            self.assertIsNotNone(d["lab"])
            self.assertTrue(d["lab"]["tablolar"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
