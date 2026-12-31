import heapq
import json
import os
import random
import shutil
import time
from collections import deque

from ayarlar import *
import veri_yapilari
from veri_yapilari import *


SOGUKTA_UYGUN_OLMAYAN_KELIMELER = [
    "sort", "atlet", "tisort", "keten",
    "babet", "sandalet", "terlik", "askili", "etek", "eteg"
]

SICAKTA_UYGUN_OLMAYAN_KELIMELER = [
    "mont", "kaban", "kase", "bogazli", "polar", "termal",
    "iclik", "bot", "cizme", "atki", "bere", "eldiven",
    "kalin", "yun", "sisirme"
]


def parca_havaya_uygun_mu(parca_adi, hedef_hava):
    ad_norm = metni_normalize_et(parca_adi)
    if hedef_hava == HAVA_SOGUK:
        return not any(
            metni_normalize_et(k) in ad_norm
            for k in SOGUKTA_UYGUN_OLMAYAN_KELIMELER
        )
    if hedef_hava == HAVA_SICAK:
        return not any(
            metni_normalize_et(k) in ad_norm
            for k in SICAKTA_UYGUN_OLMAYAN_KELIMELER
        )
    return True


MEVSIM_HAVALARI = {
    "yaz": [HAVA_SICAK],
    "kis": [HAVA_SOGUK],
    "ikisi": [HAVA_SOGUK, HAVA_SICAK]
}


# 6. DFS ile kombin arama
def gruplanmis_kombinleri_bul(
    kok, hedef_hava, hedef_ortam, mevcut_yol=None, sonuclar=None,
    yikamadakiler=()
):
    if mevcut_yol is None:
        mevcut_yol = []
    if sonuclar is None:
        sonuclar = []

    mevcut_yol.append(kok)

    if not kok.cocuklar:
        yol_adlari = [dugum.ad for dugum in mevcut_yol]
        if (
            hedef_hava in yol_adlari
            and hedef_ortam in yol_adlari
            and (kok.mevsim_secildi
                 or parca_havaya_uygun_mu(kok.ad, hedef_hava))
            and metni_normalize_et(kok.ad) not in yikamadakiler
        ):
            grup_adi = "Genel Kombin"
            for dugum in mevcut_yol:
                if dugum.dugum_tipi == "KombinGrubu":
                    grup_adi = dugum.ad
                    break

            mevcut_grup = next(
                (s for s in sonuclar if s["grup_adi"] == grup_adi), None
            )
            if mevcut_grup is None:
                mevcut_grup = {"grup_adi": grup_adi, "parcalar": []}
                sonuclar.append(mevcut_grup)
            mevcut_grup["parcalar"].append(kok)

    for cocuk in kok.cocuklar:
        gruplanmis_kombinleri_bul(
            cocuk, hedef_hava, hedef_ortam, mevcut_yol, sonuclar,
            yikamadakiler
        )

    mevcut_yol.pop()
    return sonuclar


# 7. Agac verisi
TUR_ADLARI = {
    "dis": "Dış giyim",
    "ust": "Üst giyim",
    "alt": "Alt giyim",
    "ayakkabi": "Ayakkabı",
}

VARSAYILAN_TURLER = {
    "Kalin Sisirme Mont": "dis", "Kaban / Kase Mont": "dis",
    "Polar Sweatshirt": "dis", "Sicak Tutacak Spor Mont": "dis",
    "Ince Hirka": "dis", "Kapusonlu Sweatshirt": "ust",
    "Bogazli Kazak": "ust", "Termal Iclik": "ust",
    "Fermuarli Polar": "ust", "Pamuklu Tisort": "ust",
    "Keten Gomlek": "ust", "Basic Atlet": "ust",
    "Spor Tisort": "ust", "Nefes Alan Atlet": "ust",
    "Kot Pantolon": "alt", "Kumas Pantolon": "alt",
    "Esnek Spor Tayt": "alt", "Esnek Jogger Pantolon": "alt",
    "Jean Pantolon": "alt", "Kumas Sort": "alt",
    "Ince Spor Sort": "alt", "Spor Tayt": "alt",
    "Bilekli Sneaker": "ayakkabi", "Deri Bot": "ayakkabi",
    "Yuruyus Ayakkabisi": "ayakkabi", "Kaymaz Spor Ayakkabi": "ayakkabi",
    "Sneaker": "ayakkabi", "Babet": "ayakkabi",
    "Kosu Ayakkabisi": "ayakkabi", "Hafif Spor Ayakkabi": "ayakkabi",
}


def gardirop_agacini_olustur():
    kok = GardiropDugumu("Akilli_Gardirop", "Root")
    soguk = GardiropDugumu(HAVA_SOGUK, "Hava")
    sicak = GardiropDugumu(HAVA_SICAK, "Hava")
    kok.cocuk_ekle(soguk)
    kok.cocuk_ekle(sicak)

    kombin_verisi = {
        HAVA_SOGUK: {
            "Okul": [
                ("Alternatif 1 - Spor Sik", [
                    "Kalin Sisirme Mont", "Kapusonlu Sweatshirt",
                    "Kot Pantolon", "Bilekli Sneaker"
                ]),
                ("Alternatif 2 - Klasik Sicak", [
                    "Kaban / Kase Mont", "Bogazli Kazak",
                    "Kumas Pantolon", "Deri Bot"
                ]),
            ],
            "Spor": [
                ("Alternatif 1 - Kis Sporu", [
                    "Termal Iclik", "Polar Sweatshirt",
                    "Esnek Spor Tayt", "Yuruyus Ayakkabisi"
                ]),
                ("Alternatif 2 - Dis Mekan", [
                    "Sicak Tutacak Spor Mont", "Fermuarli Polar",
                    "Esnek Jogger Pantolon", "Kaymaz Spor Ayakkabi"
                ]),
            ],
        },
        HAVA_SICAK: {
            "Okul": [
                ("Alternatif 1 - Gunluk Rahat", [
                    "Pamuklu Tisort", "Ince Hirka",
                    "Jean Pantolon", "Sneaker"
                ]),
                ("Alternatif 2 - Yazlik Sade", [
                    "Keten Gomlek", "Basic Atlet",
                    "Kumas Sort", "Babet"
                ]),
            ],
            "Spor": [
                ("Alternatif 1 - Hafif Spor", [
                    "Spor Tisort", "Ince Spor Sort",
                    "Spor Corap", "Kosu Ayakkabisi"
                ]),
                ("Alternatif 2 - Acik Hava", [
                    "Nefes Alan Atlet", "Spor Tayt",
                    "Sapka", "Hafif Spor Ayakkabi"
                ]),
            ],
        },
    }

    for hava_dugumu, hava_adi in ((soguk, HAVA_SOGUK), (sicak, HAVA_SICAK)):
        for ortam_adi, gruplar in kombin_verisi[hava_adi].items():
            ortam_dugumu = GardiropDugumu(ortam_adi, "Ortam")
            hava_dugumu.cocuk_ekle(ortam_dugumu)
            for grup_adi, kiyafet_parcalari in gruplar:
                grup_dugumu = GardiropDugumu(grup_adi, "KombinGrubu")
                ortam_dugumu.cocuk_ekle(grup_dugumu)
                for parca_adi in kiyafet_parcalari:
                    parca_dugumu = GardiropDugumu(parca_adi, "Parca")
                    parca_dugumu.tur = VARSAYILAN_TURLER.get(parca_adi)
                    grup_dugumu.cocuk_ekle(parca_dugumu)
    return kok


# 8. Agac yardimcilari
def _grup_dugumunu_bul(kok, hedef_hava, hedef_ortam, hedef_grup):
    for hava_dugumu in kok.cocuklar:
        if hava_dugumu.ad == hedef_hava:
            for ortam_dugumu in hava_dugumu.cocuklar:
                if ortam_dugumu.ad == hedef_ortam:
                    for grup_dugumu in ortam_dugumu.cocuklar:
                        if grup_dugumu.ad == hedef_grup:
                            return grup_dugumu
    return None


def grup_adlarini_getir(kok, hedef_hava, hedef_ortam):
    for hava_dugumu in kok.cocuklar:
        if hava_dugumu.ad == hedef_hava:
            for ortam_dugumu in hava_dugumu.cocuklar:
                if ortam_dugumu.ad == hedef_ortam:
                    return [g.ad for g in ortam_dugumu.cocuklar]
    return []


def parca_ekle(kok, hedef_hava, hedef_ortam, hedef_grup, parca_adi, tur=None):
    grup_dugumu = _grup_dugumunu_bul(kok, hedef_hava, hedef_ortam, hedef_grup)
    if grup_dugumu is None:
        return False
    mevcut_adlar = [metni_normalize_et(c.ad) for c in grup_dugumu.cocuklar]
    if metni_normalize_et(parca_adi) in mevcut_adlar:
        return False
    yeni_dugum = GardiropDugumu(parca_adi, "Parca")
    yeni_dugum.mevsim_secildi = True
    yeni_dugum.tur = tur
    grup_dugumu.cocuk_ekle(yeni_dugum)
    return True


def parca_cikar(kok, hedef_hava, hedef_ortam, hedef_grup, parca_adi):
    grup_dugumu = _grup_dugumunu_bul(kok, hedef_hava, hedef_ortam, hedef_grup)
    if grup_dugumu is None:
        return None
    hedef_norm = metni_normalize_et(parca_adi)
    for idx, cocuk in enumerate(grup_dugumu.cocuklar):
        if metni_normalize_et(cocuk.ad) == hedef_norm:
            grup_dugumu.cocuklar.pop(idx)
            return idx, cocuk
    return None


def tum_parcalari_topla(dugum, parcalar=None):
    if parcalar is None:
        parcalar = []
    if dugum.dugum_tipi == "Parca":
        parcalar.append(dugum.ad)
    for cocuk in dugum.cocuklar:
        tum_parcalari_topla(cocuk, parcalar)
    return parcalar


def benzersiz_adlar(adlar):
    """Ayni parca iki hava dalinda olsa da listede bir kez gorunur."""
    sonuc = {}
    for ad in adlar:
        sonuc.setdefault(metni_normalize_et(ad), ad)
    return list(sonuc.values())


def gardiroptaki_adi_bul(kok, parca_adi):
    hedef_norm = metni_normalize_et(parca_adi)
    for ad in tum_parcalari_topla(kok):
        if metni_normalize_et(ad) == hedef_norm:
            return ad
    return None


# 8b. JSON kalicilik
OKUMA_HATALARI = (OSError, ValueError, KeyError, TypeError)


def agaci_sozluge_cevir(dugum):
    return {
        "ad": dugum.ad,
        "dugum_tipi": dugum.dugum_tipi,
        "mevsim_secildi": dugum.mevsim_secildi,
        "tur": dugum.tur,
        "cocuklar": [agaci_sozluge_cevir(c) for c in dugum.cocuklar]
    }


def sozlukten_agac_kur(veri, derinlik=0):
    if derinlik > 4 or not isinstance(veri, dict):
        raise ValueError("gecersiz kayit yapisi")
    ad, tip, tur = veri["ad"], veri["dugum_tipi"], veri.get("tur")
    cocuklar = veri.get("cocuklar", [])
    if (not isinstance(ad, str) or not ad.strip() or not isinstance(tip, str)
            or not isinstance(cocuklar, list)
            or (tur is not None and tur not in TUR_ADLARI)):
        raise ValueError("gecersiz dugum")
    dugum = GardiropDugumu(ad, tip)
    dugum.mevsim_secildi = bool(veri.get("mevsim_secildi", False))
    dugum.tur = tur
    for c in cocuklar:
        dugum.cocuk_ekle(sozlukten_agac_kur(c, derinlik + 1))
    return dugum


def agac_gecerli_mi(kok):
    if kok.ad != "Akilli_Gardirop":
        return False
    if {h.ad for h in kok.cocuklar} != {HAVA_SOGUK, HAVA_SICAK}:
        return False
    grup_sayilari = {}
    for hava in kok.cocuklar:
        if {o.ad for o in hava.cocuklar} != {"Okul", "Spor"}:
            return False
        for ortam in hava.cocuklar:
            if not ortam.cocuklar:
                return False
            grup_sayilari[(hava.ad, ortam.ad)] = len(ortam.cocuklar)
            for grup in ortam.cocuklar:
                if any(parca.cocuklar for parca in grup.cocuklar):
                    return False
    return all(
        grup_sayilari[(HAVA_SOGUK, o)] == grup_sayilari[(HAVA_SICAK, o)]
        for o in ("Okul", "Spor")
    )


def _dosyadan_oku(dosya):
    with open(dosya, encoding="utf-8") as f:
        veri = json.load(f)
    kok = sozlukten_agac_kur(veri["agac"])
    if not agac_gecerli_mi(kok):
        raise ValueError("beklenen agac yapisi yok")
    kuyruk = veri.get("yikama_kuyrugu", [])
    if not isinstance(kuyruk, list):
        raise ValueError("gecersiz kuyruk")
    kuyruk = [
        p for p in kuyruk
        if isinstance(p, str) and gardiroptaki_adi_bul(kok, p) is not None
    ]
    return kok, kuyruk


def kaydet_dosyaya(kok, kuyruk_listesi, gecmis=None):
    yol = KAYIT_DOSYASI
    veri = {
        "surum": 1,
        "agac": agaci_sozluge_cevir(kok),
        "yikama_kuyrugu": list(kuyruk_listesi),
        "giyim_gecmisi": dict(gecmis or {})
    }
    gecici = yol + ".tmp"
    try:
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
        try:
            _dosyadan_oku(yol)
            shutil.copy2(yol, yol + ".yedek")
        except OKUMA_HATALARI:
            pass
        os.replace(gecici, yol)
        return True
    except OSError as hata:
        print("Kayit yazilamadi:", hata)
        return False


def kayittan_yukle():
    yol = KAYIT_DOSYASI
    ana_bozuk = False
    for dosya, yedek_mi in ((yol, False), (yol + ".yedek", True)):
        if not os.path.exists(dosya):
            continue
        try:
            kok, kuyruk = _dosyadan_oku(dosya)
        except OKUMA_HATALARI as hata:
            print("Kayit dosyasi okunamadi:", dosya, hata)
            if not yedek_mi:
                ana_bozuk = True
                try:
                    os.replace(dosya, dosya + ".bozuk")
                except OSError:
                    pass
            continue
        if yedek_mi:
            return kok, kuyruk, "Ana kayıt okunamadı; gardırop yedekten yüklendi."
        return kok, kuyruk, "Kayıtlı gardırop yüklendi."
    if ana_bozuk:
        return None, None, "Kayıt dosyası okunamadı; varsayılan gardırop yüklendi."
    return None, None, None


def gecmisi_oku():
    for yol in (KAYIT_DOSYASI, KAYIT_DOSYASI + ".yedek"):
        try:
            with open(yol, encoding="utf-8") as f:
                veri = json.load(f).get("giyim_gecmisi", {})
            return {k: v for k, v in veri.items() if isinstance(v, int)}
        except (OSError, ValueError, AttributeError):
            continue
    return {}


def oncelik_sirasi(adlar, gecmis):
    """Min-heap: en uzun suredir giyilmeyen parca once gelir."""
    yigin = [(gecmis.get(metni_normalize_et(a), 0), i, a) for i, a in enumerate(adlar)]
    heapq.heapify(yigin)
    return [heapq.heappop(yigin)[2] for _ in range(len(yigin))]


AKSESUARLAR = {
    "çok soğuk": ["Bere", "Atkı", "Eldiven", "Kalın Çorap"],
    "serin": ["Çorap"],
    "ılık": ["Çorap"],
    "sıcak": ["Şapka"],
}


def sicaklik_kademesi(derece):
    if derece < 0:
        return "çok soğuk"
    if derece < SICAKLIK_ESIGI:
        return "serin"
    return "ılık" if derece < 22 else "sıcak"


def gardirop_tum_parcalarini_sirala(parca_listesi):
    return merge_sort_sirala(list(parca_listesi))


def siralama_algoritmalarini_kiyasla(parca_listesi):
    kopya = list(parca_listesi)
    rapor = []
    for ad, fn in (
        ("Merge Sort O(n log n)", merge_sort_sirala),
        ("Insertion Sort O(n^2) [yerellik]", insertion_sort_normalize),
        ("Selection Sort O(n^2) [az takas]", selection_sort_normalize),
    ):
        t0 = time.perf_counter()
        _ = fn(kopya)
        sure_ms = (time.perf_counter() - t0) * 1000.0
        rapor.append((ad, sure_ms))
    return rapor


def siralama_detayli_kiyasla(parca_listesi, sentetik_boyut=None):
    """Sure (ms) ve gercek karsilastirma sayisi ile uc siralamayi kiyaslar."""
    if sentetik_boyut:
        rng = random.Random(42)
        ornek = [f"Parca_{rng.randint(1000, 9999)}_{i}" for i in range(sentetik_boyut)]
    else:
        ornek = list(parca_listesi)

    sayac = [0]
    asil_normalize = veri_yapilari.metni_normalize_et

    class _OlculenStr(str):
        def __lt__(self, other):
            sayac[0] += 1
            return str.__lt__(self, other)

        def __le__(self, other):
            sayac[0] += 1
            return str.__le__(self, other)

        def __gt__(self, other):
            sayac[0] += 1
            return str.__gt__(self, other)

    def _sarmali_normalize(metin):
        return _OlculenStr(asil_normalize(metin))

    sonuclar = []
    for ad, fn in (
        ("Merge Sort O(n log n)", merge_sort_sirala),
        ("Insertion Sort O(n^2)", insertion_sort_normalize),
        ("Selection Sort O(n^2)", selection_sort_normalize),
    ):
        t0 = time.perf_counter()
        _ = fn(ornek)
        sure_ms = (time.perf_counter() - t0) * 1000.0

        sayac[0] = 0
        veri_yapilari.metni_normalize_et = _sarmali_normalize
        try:
            _ = fn(ornek)
        finally:
            veri_yapilari.metni_normalize_et = asil_normalize
        sonuclar.append({
            "ad": ad,
            "sure_ms": round(sure_ms, 3),
            "karsilastirma": sayac[0],
        })
    return {
        "n": len(ornek),
        "sentetik": bool(sentetik_boyut),
        "sonuclar": sonuclar,
    }


# 10. Hash Indeksi (O(1) arama) ve Sorgu Maliyeti Kiyaslama
class ParcaIndeksi:
    def __init__(self, kok=None):
        self._indeks = HashTablosu(baslangic_kapasite=32)
        if kok is not None:
            self.yeniden_kur(kok)

    def yeniden_kur(self, kok):
        self._indeks.clear()
        for hava in kok.cocuklar:
            for ortam in hava.cocuklar:
                for grup in ortam.cocuklar:
                    for parca in grup.cocuklar:
                        norm = metni_normalize_et(parca.ad)
                        mevcut = self._indeks.get(norm)
                        if mevcut is None:
                            self._indeks[norm] = [(hava.ad, ortam.ad, grup.ad, parca)]
                        else:
                            mevcut.append((hava.ad, ortam.ad, grup.ad, parca))

    def bul(self, parca_adi):
        return self._indeks.get(metni_normalize_et(parca_adi))

    def kanonik_ad(self, parca_adi):
        kayitlar = self.bul(parca_adi)
        return kayitlar[0][3].ad if kayitlar else None

    def var_mi(self, parca_adi):
        return self.bul(parca_adi) is not None

    def istatistik(self):
        return self._indeks.istatistik()


def arama_maliyeti_kiyasla(kok, indeks, parca_listesi, hedef):
    """Full Tree Scan O(n) vs Binary Search O(log n) vs Hash Index O(1)."""
    hedef_norm = metni_normalize_et(hedef)

    # 1. Tam agac taramasi (DFS)
    scan_adim = 0
    scan_bulundu = False

    def _tara(dugum):
        nonlocal scan_adim, scan_bulundu
        if scan_bulundu:
            return
        if dugum.dugum_tipi == "Parca":
            scan_adim += 1
            if metni_normalize_et(dugum.ad) == hedef_norm:
                scan_bulundu = True
                return
        for c in dugum.cocuklar:
            _tara(c)

    t0 = time.perf_counter()
    _tara(kok)
    scan_ms = (time.perf_counter() - t0) * 1000.0

    # 2. Ikili arama (sirali benzersiz liste)
    sirali = merge_sort_sirala(list(parca_listesi))
    t0 = time.perf_counter()
    bs_idx, bs_adim = binary_search_adim(sirali, hedef)
    bs_ms = (time.perf_counter() - t0) * 1000.0

    # 3. Hash indeks aramasi
    t0 = time.perf_counter()
    hash_sonuc = indeks.bul(hedef)
    hash_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "hedef": hedef,
        "bulundu": bool(hash_sonuc),
        "sonuclar": [
            {"yontem": "Full Tree Scan O(n)", "adim": scan_adim, "sure_ms": round(scan_ms, 4)},
            {"yontem": "Binary Search O(log n)", "adim": bs_adim, "sure_ms": round(bs_ms, 4)},
            {"yontem": "Hash Index O(1)", "adim": 1, "sure_ms": round(hash_ms, 4)},
        ],
        "bulunma_detay": {
            "scan": scan_bulundu,
            "binary": bs_idx >= 0,
            "hash": bool(hash_sonuc),
        },
    }


# 11. Kiyafet Uyum Grafi (Agirlikli Yonsuz Graf - Adjacency List + BFS)
_SPOR_ANAHTAR = ("spor", "tayt", "jogger", "kosu", "atlet", "sort", "sneaker", "polar", "termal")
_KLASIK_ANAHTAR = ("kaban", "kase", "kumas", "bot", "keten", "babet", "bogazli")


def _stil_etiketi(parca_adi):
    norm = metni_normalize_et(parca_adi)
    if any(k in norm for k in _SPOR_ANAHTAR):
        return "spor"
    if any(k in norm for k in _KLASIK_ANAHTAR):
        return "klasik"
    return "gunluk"


class KiyafetUyumGrafi:
    def __init__(self):
        self._komsular = {}  # ad -> {komsu_ad: skor}
        self._turler = {}    # ad -> tur
        self._norm_map = {}  # norm -> kanonik ad

    def dugum_ekle(self, ad, tur=None):
        norm = metni_normalize_et(ad)
        if norm in self._norm_map:
            return self._norm_map[norm]
        self._norm_map[norm] = ad
        self._komsular[ad] = {}
        self._turler[ad] = tur
        return ad

    def kenar_ekle(self, a, b, skor):
        if metni_normalize_et(a) == metni_normalize_et(b):
            return
        ka = self.dugum_ekle(a)
        kb = self.dugum_ekle(b)
        skor = max(1, min(10, int(skor)))
        mevcut = self._komsular[ka].get(kb, 0)
        if skor > mevcut:
            self._komsular[ka][kb] = skor
            self._komsular[kb][ka] = skor

    def kanonik_ad(self, ad):
        return self._norm_map.get(metni_normalize_et(ad))

    def bfs_uyumlu_bul(self, baslangic, min_skor=6, max_derinlik=2):
        kok_ad = self.kanonik_ad(baslangic)
        if kok_ad is None:
            return []
        ziyaret = {kok_ad}
        kuyruk = deque([(kok_ad, 0, 10)])
        sonuclar = []
        while kuyruk:
            mevcut, derinlik, min_yol_skoru = kuyruk.popleft()
            if derinlik >= max_derinlik:
                continue
            for komsu, skor in self._komsular[mevcut].items():
                if komsu in ziyaret or skor < min_skor:
                    continue
                ziyaret.add(komsu)
                yol_skoru = min(min_yol_skoru, skor)
                sonuclar.append((komsu, self._turler.get(komsu), skor, derinlik + 1))
                kuyruk.append((komsu, derinlik + 1, yol_skoru))
        sonuclar.sort(key=lambda x: (x[3], -x[2], metni_normalize_et(x[0])))
        return sonuclar

    def istatistik(self):
        kenar_toplam = sum(len(k) for k in self._komsular.values()) // 2
        return {"dugum": len(self._komsular), "kenar": kenar_toplam}


def uyum_grafini_olustur(kok):
    """Agactaki kombin gruplari ve stil uyumuna gore agirlikli graf kurar."""
    graf = KiyafetUyumGrafi()
    ortam_parcalari = {}  # (hava, ortam) -> list[(ad, tur)]

    for hava in kok.cocuklar:
        for ortam in hava.cocuklar:
            anahtar = (hava.ad, ortam.ad)
            ortam_parcalari.setdefault(anahtar, [])
            for grup in ortam.cocuklar:
                grup_uyeleri = [(p.ad, p.tur) for p in grup.cocuklar]
                for ad, tur in grup_uyeleri:
                    graf.dugum_ekle(ad, tur)
                    ortam_parcalari[anahtar].append((ad, tur))
                # Ayni kombin grubundaki parcalar yuksek uyum (9) alir
                for i in range(len(grup_uyeleri)):
                    for j in range(i + 1, len(grup_uyeleri)):
                        a, ta = grup_uyeleri[i]
                        b, tb = grup_uyeleri[j]
                        skor = 9 if ta != tb else 6
                        graf.kenar_ekle(a, b, skor)

    # Ayni hava ve ortamda farkli turler arasi stil uyumu
    for uyeler in ortam_parcalari.values():
        benzersiz = {}
        for ad, tur in uyeler:
            benzersiz.setdefault(ad, tur)
        liste = list(benzersiz.items())
        for i in range(len(liste)):
            for j in range(i + 1, len(liste)):
                a, ta = liste[i]
                b, tb = liste[j]
                if ta and tb and ta == tb:
                    continue
                sa, sb = _stil_etiketi(a), _stil_etiketi(b)
                if sa == sb:
                    graf.kenar_ekle(a, b, 8)
                elif "gunluk" in (sa, sb):
                    graf.kenar_ekle(a, b, 6)
    return graf


# 12. Hollanda Bayragi, Bloom Filter ve Huffman Yardimcilari
def hollanda_bayragi_giyim_bolumle(parcalar, gecmis):
    """Parcalari tek geciste Hic / Eski / Yakin zamanda giyilen olarak 3 gruba ayirir."""
    veri = [(ad, gecmis.get(metni_normalize_et(ad), 0)) for ad in parcalar]
    en_son = max((s for _, s in veri), default=0)
    orta_esik = en_son / 2.0 if en_son > 0 else 0

    def _sinif(oge):
        sira = oge[1]
        if sira == 0:
            return 0  # Hic giyilmedi / en yuksek oncelik
        if sira <= orta_esik:
            return 1  # Normal (daha once giyildi)
        return 2      # Yakin zamanda giyildi

    bolum, (s1, s2) = hollanda_bayragi_bolumle(veri, _sinif)
    return {
        "az": [x[0] for x in bolum[:s1]],
        "normal": [x[0] for x in bolum[s1:s2]],
        "cok": [x[0] for x in bolum[s2:]],
        "sinirlar": (s1, s2),
    }


def bloom_filtresi_kur(kok):
    bf = BloomFiltresi(boyut=512, hash_sayisi=4)
    for ad in benzersiz_adlar(tum_parcalari_topla(kok)):
        bf.ekle(ad)
    return bf


def huffman_kayit_raporu(kok, kuyruk_listesi, gecmis=None):
    veri = {
        "surum": 1,
        "agac": agaci_sozluge_cevir(kok),
        "yikama_kuyrugu": list(kuyruk_listesi),
        "giyim_gecmisi": dict(gecmis or {}),
    }
    metin = json.dumps(veri, ensure_ascii=False, indent=2)
    rapor = huffman_sikistir(metin)
    cozuldu = huffman_coz(rapor["bit_metni"], rapor["kod_tablosu"]) == metin
    return {
        "orijinal_bayt": rapor["orijinal_bayt"],
        "sikistirilmis_bayt": rapor["sikistirilmis_bayt"],
        "sikistirilmis_bit": rapor["sikistirilmis_bit"],
        "oran_yuzde": rapor["oran_yuzde"],
        "benzersiz_karakter": len(rapor["kod_tablosu"]),
        "kayipsiz_dogrulandi": cozuldu,
    }
