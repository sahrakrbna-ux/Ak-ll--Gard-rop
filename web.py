"""Web arayuzu:  python web.py  ->  http://127.0.0.1:8765"""
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

import arayuz
from sayfa import SAYFA
from arayuz import *
from arayuz import _grup_dugumunu_bul, _HAVA_ONBELLEK

PORT = 8765


class WebGardirop(arayuz.GardiropUygulamasi):
    def __init__(self):
        self.onay = arayuz.messagebox = Onay()
        self.pencere = None
        agac, kuyruk, mesaj = kayittan_yukle()
        self.agac_koku = agac or gardirop_agacini_olustur()
        self.islem_yigini = IslemYigini()
        self.ileri_yigin = IslemYigini()
        self.yikama_kuyrugu = IslemKuyrugu()
        self.yikama_kuyrugu.yeniden_kur(kuyruk or [])
        self.kombin_onbellegi = LRUKombinOnbellegi()
        self.agac_surumu, self.oneri_sirasi = 1, 0
        self.kayit_uyarildi = False
        self.giyim_gecmisi = gecmisi_oku()
        self.gardirop_liste = benzersiz_adlar(tum_parcalari_topla(self.agac_koku))
        self.parca_indeksi = ParcaIndeksi(self.agac_koku)
        self.uyum_grafi = uyum_grafini_olustur(self.agac_koku)
        self.bloom_filtresi = bloom_filtresi_kur(self.agac_koku)
        self.son_lab = None
        self.parca_girdisi, self.sonuc_alani = Deger(), Metin()
        self.ortam_degiskeni, self.grup_degiskeni = Deger("Okul"), Deger()
        self.mevsim_degiskeni, self.tur_degiskeni = Deger("yok"), Deger("yok")
        # Hava istegi arka planda yapilir; o zamana kadar varsayilan sicaklik kullanilir.
        self.guncel_sicaklik = VARSAYILAN_SICAKLIK
        self.sicaklik_degiskeni = Deger("Hava durumu alınıyor...")
        self._hava_is_parcacigi, self._hava_sonucu = None, None
        self.havayi_iste()
        self.grup_seceneklerini_guncelle()
        if mesaj:
            self.sonuc_alani.v += "\n" + mesaj

    def gruplar(self):
        return grup_adlarini_getir(self.agac_koku, *self.aktif_hava_ve_ortam())

    def grup_seceneklerini_guncelle(self):
        if self.grup_degiskeni.get() not in self.gruplar():
            self.grup_degiskeni.set(self.gruplar()[0])
        self.kiyafet_listesini_goster()

    def havayi_iste(self, zorla=False, bildir=False):
        """Ag istegini ayri is parcaciginda baslatir; sunucu beklemez."""
        if self._hava_is_parcacigi is not None:
            return
        self._hava_bildir = bildir

        def calis():
            self._hava_sonucu = hava_sicakligini_getir(zorla=zorla)

        self._hava_is_parcacigi = threading.Thread(target=calis, daemon=True)
        self._hava_is_parcacigi.start()

    def havayi_uygula(self):
        """Biten istegin sonucunu ana is parcaciginda uygular."""
        t = self._hava_is_parcacigi
        if t is None or t.is_alive():
            return
        sira = self.gruplar().index(self.grup_degiskeni.get())
        self.sicaklik_gostergesini_guncelle(sonuc=self._hava_sonucu or (None, False))
        self.grup_degiskeni.set(self.gruplar()[sira])
        self._hava_is_parcacigi = self._hava_sonucu = None
        if self._hava_bildir:
            self.kiyafet_listesini_goster("Hava durumu yenilendi.")

    def yenile(self):
        self.sicaklik_degiskeni.set("Hava durumu yenileniyor...")
        self.havayi_iste(zorla=True, bildir=True)

    def lab_sirala(self):
        mevcut = siralama_detayli_kiyasla(self.gardirop_liste)
        buyuk = siralama_detayli_kiyasla([], sentetik_boyut=600)
        self.son_lab = {
            "baslik": "Sıralama Algoritmaları Kıyası (Süre + Karşılaştırma)",
            "not": "Küçük n değerinde Insertion Sort özyineleme maliyeti olmadığı için hızlı olabilir; n büyüdükçe O(n log n) Merge Sort belirgin biçimde öne geçer.",
            "tablolar": [
                {
                    "ad": f"Mevcut gardırop (n = {mevcut['n']})",
                    "satirlar": [
                        [s["ad"], f"{s['sure_ms']:.3f} ms", f"{s['karsilastirma']} karşılaştırma"]
                        for s in mevcut["sonuclar"]
                    ],
                },
                {
                    "ad": f"Sentetik büyük veri (n = {buyuk['n']})",
                    "satirlar": [
                        [s["ad"], f"{s['sure_ms']:.3f} ms", f"{s['karsilastirma']} karşılaştırma"]
                        for s in buyuk["sonuclar"]
                    ],
                },
            ],
        }

    def lab_arama(self):
        hedef = self.parca_girdisi.get().strip() or (self.gardirop_liste[-1] if self.gardirop_liste else "Deri Bot")
        rapor = arama_maliyeti_kiyasla(self.agac_koku, self.parca_indeksi, self.gardirop_liste, hedef)
        durum = "Bulundu" if rapor["bulundu"] else "Bulunamadı"
        self.son_lab = {
            "baslik": f"Arama & Sorgu Maliyeti Kıyası: '{rapor['hedef']}' ({durum})",
            "not": "Full Tree Scan her düğümü tek tek dolaşır; Binary Search sıralı listede aralığı ikiye böler; Hash Index doğrudan kovaya gider.",
            "tablolar": [
                {
                    "ad": "Yöntem / Adım Sayısı / Süre",
                    "satirlar": [
                        [s["yontem"], f"{s['adim']} adım", f"{s['sure_ms']:.4f} ms"]
                        for s in rapor["sonuclar"]
                    ],
                }
            ],
        }

    def lab_hollanda(self):
        sonuc = hollanda_bayragi_giyim_bolumle(self.gardirop_liste, self.giyim_gecmisi)
        self.son_lab = {
            "baslik": "Hollanda Bayrağı Algoritması (3'lü Bölümleme — O(n), tek geçiş)",
            "not": "Bölümleme 'Bunu giydim' geçmiş sırasına göre parçaları tek geçişte 3 kovaya ayırır.",
            "tablolar": [
                {
                    "ad": f"Sınırlar: {sonuc['sinirlar']}",
                    "satirlar": [
                        ["Hiç / Az giyilen (öncelikli)", f"{len(sonuc['az'])} parça", ", ".join(sonuc["az"][:8]) + ("…" if len(sonuc["az"]) > 8 else "")],
                        ["Eski giyilen (normal)", f"{len(sonuc['normal'])} parça", ", ".join(sonuc["normal"][:8]) or "—"],
                        ["Yakın zamanda giyilen", f"{len(sonuc['cok'])} parça", ", ".join(sonuc["cok"][:8]) or "—"],
                    ],
                }
            ],
        }

    def lab_bloom(self):
        sorgu = self.parca_girdisi.get().strip() or "Olmayan Parca"
        bf_sonuc = self.bloom_filtresi.olabilir_mi(sorgu)
        gercek = self.parca_indeksi.var_mi(sorgu)
        istat = self.bloom_filtresi.istatistik()
        yorum = (
            "Kesinlikle gardıropta YOK (Bloom Filter doğruladı)."
            if not bf_sonuc
            else ("Gardıropta VAR (doğru pozitif)." if gercek else "YANLIŞ POZİTİF: bitler çakıştı ama gerçekte yok.")
        )
        self.son_lab = {
            "baslik": f"Bloom Filter Ön Kontrolü: '{sorgu}'",
            "not": yorum,
            "tablolar": [
                {
                    "ad": "Bit Dizisi İstatistikleri",
                    "satirlar": [
                        ["Bit dizisi boyutu", f"{istat['boyut_bit']} bit", f"{istat['hash_sayisi']} hash"],
                        ["Eklenen parça", f"{istat['eklenen']}", f"Doluluk: %{istat['doluluk_yuzde']}"],
                        ["Tahmini yanlış pozitif", f"%{istat['tahmini_fp_yuzde']}", "Yanlış negatif olasılığı: %0"],
                    ],
                }
            ],
        }

    def lab_hash(self):
        hi = self.parca_indeksi.istatistik()
        li = self.kombin_onbellegi.hash_istatistik()
        isabet, iska, oran = self.kombin_onbellegi.istatistik()
        gi = self.uyum_grafi.istatistik()
        self.son_lab = {
            "baslik": "Hash Table, Çift Yönlü Bağlı Liste, LRU & Yığın Durumu",
            "not": "LRUKombinOnbellegi artık Python OrderedDict yerine kendi HashTablosu (chaining + rehash) ve CiftYonluBagliListe sınıflarıyla çalışır.",
            "tablolar": [
                {
                    "ad": "Parça İndeksi (HashTablosu)",
                    "satirlar": [
                        ["Kapasite / Eleman", f"{hi['kapasite']} kova", f"{hi['eleman']} kayıt"],
                        ["Yük faktörü / Rehash", f"{hi['yuk_faktoru']}", f"{hi['rehash']} yeniden boyutlama"],
                        ["Çakışma / En uzun zincir", f"{hi['cakisma']} çakışma", f"max {hi['en_uzun_zincir']}"],
                    ],
                },
                {
                    "ad": "LRU Önbellek + Yığın + Graf",
                    "satirlar": [
                        ["LRU Hit / Miss", f"{isabet} / {iska}", f"%{oran:.1f} isabet"],
                        ["LRU Hash Tablosu", f"{li['kapasite']} kova", f"{li['cakisma']} çakışma"],
                        ["Undo / Redo Yığın", f"Undo: {len(self.islem_yigini)}", f"Redo: {len(self.ileri_yigin)}"],
                        ["Kıyafet Uyum Grafı", f"{gi['dugum']} düğüm", f"{gi['kenar']} kenar"],
                    ],
                },
            ],
        }

    def lab_huffman(self):
        rapor = huffman_kayit_raporu(self.agac_koku, self.yikama_kuyrugu.listele(), self.giyim_gecmisi)
        self.son_lab = {
            "baslik": "Huffman Kodlama ile Kayıt Sıkıştırma Demosu",
            "not": "Sıkıştırılmış bit dizisi tekrar çözülerek orijinal JSON ile birebir eşitliği doğrulandı.",
            "tablolar": [
                {
                    "ad": "gardirop_verisi.json Sıkıştırma Özeti",
                    "satirlar": [
                        ["Orijinal boyut", f"{rapor['orijinal_bayt']} bayt", f"{rapor['benzersiz_karakter']} benzersiz karakter"],
                        ["Huffman boyutu", f"{rapor['sikistirilmis_bayt']} bayt", f"{rapor['sikistirilmis_bit']} bit"],
                        ["Tasarruf oranı", f"%{rapor['oran_yuzde']}", "Kayıpsız doğrulama: " + ("✅" if rapor["kayipsiz_dogrulandi"] else "❌")],
                    ],
                }
            ],
        }

    def durum(self):
        _, ortam = self.aktif_hava_ve_ortam()
        dolaplar = []
        for hava, baslik in ((HAVA_SOGUK, "Kışlık"), (HAVA_SICAK, "Yazlık")):
            dugum = _grup_dugumunu_bul(self.agac_koku, hava, ortam, self.mevsim_grubu(hava))
            dolaplar.append({"baslik": baslik, "parcalar": [
                [p.ad, TUR_ADLARI.get(p.tur, "Aksesuar")] for p in dugum.cocuklar]})
        return {"hava": self.sicaklik_degiskeni.get(), "ortam": ortam,
                "grup": self.grup_degiskeni.get(), "gruplar": self.gruplar(),
                "dolaplar": dolaplar, "kuyruk": self.yikama_kuyrugu.listele(),
                "metin": self.sonuc_alani.v, "soru": self.onay.soru,
                "undo_say": len(self.islem_yigini), "redo_say": len(self.ileri_yigin),
                "lab": self.son_lab,
                "hava_bekliyor": self._hava_is_parcacigi is not None}

    def islem(self, v):
        v = {k: d for k, d in v.items() if isinstance(d, (str, bool))}
        self.havayi_uygula()
        if v.get("komut") == "durum":  # yalnizca yoklama: ekrani degistirmez
            self.onay.soru = None
            return self.durum()
        komutlar = {
            "ekle": self.parca_ekle_olayi, "cikar": self.parca_cikar_olayi,
            "geri": self.son_islemi_geri_al, "ileri": self.son_islemi_ileri_al,
            "oner": self.kombinleri_goster, "uyumlu": self.uyumlu_parcalari_goster,
            "sirala": self.parcalari_sirala_olayi, "gardiroptakiler": self.gardiroptakileri_goster,
            "yika": self.yikama_kuyruguna_ekle,
            "fifo": self.yikama_kuyrugundan_cikar, "temizle": self.secileni_temizle,
            "giydim": self.giydim, "yenile": self.yenile,
            "sec": self.grup_seceneklerini_guncelle,
            "lab_sirala": self.lab_sirala, "lab_arama": self.lab_arama,
            "lab_hollanda": self.lab_hollanda, "lab_bloom": self.lab_bloom,
            "lab_hash": self.lab_hash, "lab_huffman": self.lab_huffman,
        }
        if v.get("komut") and not str(v.get("komut")).startswith("lab_"):
            self.son_lab = None
        self.onay.soru, self.onay.onayli = None, bool(v.get("onay"))
        self.parca_girdisi.set(str(v.get("ad", ""))[:60])
        self.mevsim_degiskeni.set(v.get("mevsim") or "yok")
        self.tur_degiskeni.set(v.get("tur") or "yok")
        if v.get("ortam") in ("Okul", "Spor"):
            self.ortam_degiskeni.set(v["ortam"])
        if v.get("grup") in self.gruplar():
            self.grup_degiskeni.set(v["grup"])
        else:
            self.grup_degiskeni.set(self.gruplar()[0])
        if v.get("komut") in komutlar:
            komutlar[v["komut"]]()
        return self.durum()


class Istek(BaseHTTPRequestHandler):
    def yanit(self, kod, govde, tip="application/json"):
        veri = govde.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", tip + "; charset=utf-8")
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def yerel_mi(self):
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if self.path == "/" and self.yerel_mi():
            self.yanit(200, SAYFA, "text/html")
        else:
            self.yanit(404, "{}")

    def do_POST(self):
        # Yalnizca yerel sayfadan gelen JSON istekleri kabul edilir.
        if (self.path != "/api" or not self.yerel_mi()
                or self.headers.get("Content-Type") != "application/json"):
            return self.yanit(403, "{}")
        try:
            boy = max(0, min(int(self.headers.get("Content-Length", 0)), 4096))
            istek = json.loads(self.rfile.read(boy))
            assert isinstance(istek, dict)
        except (ValueError, AssertionError):
            return self.yanit(400, "{}")
        self.yanit(200, json.dumps(self.server.uygulama.islem(istek), ensure_ascii=False))


def baslat():
    sunucu = HTTPServer(("127.0.0.1", PORT), Istek)
    sunucu.uygulama = WebGardirop()
    print(f"http://127.0.0.1:{PORT}  (kapatmak icin Ctrl+C)")
    webbrowser.open(f"http://127.0.0.1:{PORT}")
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        sunucu.server_close()


if __name__ == "__main__":
    baslat()
