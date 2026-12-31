from collections import OrderedDict, deque
import hashlib
import heapq
import math
import zlib

from ayarlar import *


# 1. N-ary Tree (Cok Dalli Agac) dugum sinifi
class GardiropDugumu:
    def __init__(self, ad, dugum_tipi):
        self.ad = ad
        self.dugum_tipi = dugum_tipi
        self.cocuklar = []
        self.mevsim_secildi = False
        self.tur = None

    def cocuk_ekle(self, cocuk_dugum):
        self.cocuklar.append(cocuk_dugum)


# 2. Yigin (Stack - LIFO) sinifi
class IslemYigini:
    def __init__(self, limit=GERI_AL_LIMITI):
        self._yigin = deque(maxlen=limit)

    def ekle(self, islem):
        self._yigin.append(islem)

    def cikar(self):
        if self.bos_mu():
            return None
        return self._yigin.pop()

    def temizle(self):
        self._yigin.clear()

    def bos_mu(self):
        return len(self._yigin) == 0

    def __len__(self):
        return len(self._yigin)


# 3. Kuyruk (Queue - FIFO) sinifi
class IslemKuyrugu:
    def __init__(self):
        self._kuyruk = deque()

    def kuyruga_ekle(self, oge):
        self._kuyruk.append(oge)

    def siradan_cikar(self):
        if self.bos_mu():
            return None
        return self._kuyruk.popleft()

    def bos_mu(self):
        return len(self._kuyruk) == 0

    def listele(self):
        return list(self._kuyruk)

    def yeniden_kur(self, ogeler):
        self._kuyruk = deque(ogeler)


# 3a. Cift Yonlu Bagli Liste (Doubly Linked List) - O(1) ekle/sil/basa-sona tasi
class CiftYonluBagliDugum:
    def __init__(self, anahtar, deger):
        self.anahtar = anahtar
        self.deger = deger
        self.onceki = None
        self.sonraki = None


class CiftYonluBagliListe:
    def __init__(self):
        self.bas = None
        self.son = None
        self._uzunluk = 0

    def sona_ekle(self, anahtar, deger):
        dugum = CiftYonluBagliDugum(anahtar, deger)
        if self.son is None:
            self.bas = self.son = dugum
        else:
            dugum.onceki = self.son
            self.son.sonraki = dugum
            self.son = dugum
        self._uzunluk += 1
        return dugum

    def sil(self, dugum):
        if dugum is None:
            return
        if dugum.onceki is None and dugum.sonraki is None and self.bas is not dugum:
            return
        if dugum.onceki is not None:
            dugum.onceki.sonraki = dugum.sonraki
        else:
            self.bas = dugum.sonraki
        if dugum.sonraki is not None:
            dugum.sonraki.onceki = dugum.onceki
        else:
            self.son = dugum.onceki
        dugum.onceki = None
        dugum.sonraki = None
        self._uzunluk -= 1

    def sona_tasi(self, dugum):
        if dugum is self.son:
            return
        self.sil(dugum)
        if self.son is None:
            self.bas = self.son = dugum
        else:
            dugum.onceki = self.son
            dugum.sonraki = None
            self.son.sonraki = dugum
            self.son = dugum
        self._uzunluk += 1

    def bastan_cikar(self):
        if self.bas is None:
            return None
        dugum = self.bas
        self.sil(dugum)
        return dugum

    def temizle(self):
        self.bas = None
        self.son = None
        self._uzunluk = 0

    def listele(self):
        sonuc = []
        mevcut = self.bas
        while mevcut is not None:
            sonuc.append((mevcut.anahtar, mevcut.deger))
            mevcut = mevcut.sonraki
        return sonuc

    def __len__(self):
        return self._uzunluk


# 3b. Kendi Hash Tablomuz (Separate Chaining + Load Factor + Rehashing)
def _hash_degeri(anahtar):
    """Str, int, tuple ve frozenset icin deterministik polinom hash."""
    if isinstance(anahtar, str):
        h = 0
        for ch in anahtar:
            h = (h * 131 + ord(ch)) & 0x7FFFFFFF
        return h
    if isinstance(anahtar, (int, bool)):
        return abs(int(anahtar)) * 2654435761 & 0x7FFFFFFF
    if isinstance(anahtar, tuple):
        h = 17
        for item in anahtar:
            h = (h * 31 + _hash_degeri(item)) & 0x7FFFFFFF
        return h
    if isinstance(anahtar, frozenset):
        # Sira bagimsiz birlesim
        h = 0
        for item in anahtar:
            h ^= _hash_degeri(item)
        return h & 0x7FFFFFFF
    return abs(hash(anahtar)) & 0x7FFFFFFF


class HashTablosu:
    def __init__(self, baslangic_kapasite=16, max_yuk_faktoru=0.75):
        self._baslangic_kapasite = max(4, int(baslangic_kapasite))
        self._kapasite = self._baslangic_kapasite
        self._max_yuk = max_yuk_faktoru
        self._kovalar = [[] for _ in range(self._kapasite)]
        self._eleman_sayisi = 0
        self.cakisma_sayisi = 0
        self.yeniden_boyutlandirma_sayisi = 0

    def _indeks(self, anahtar, kapasite=None):
        kap = self._kapasite if kapasite is None else kapasite
        return _hash_degeri(anahtar) % kap

    def _yeniden_boyutlandir(self, yeni_kapasite):
        eski_kovalar = self._kovalar
        self._kapasite = yeni_kapasite
        self._kovalar = [[] for _ in range(yeni_kapasite)]
        self.cakisma_sayisi = 0
        self.yeniden_boyutlandirma_sayisi += 1
        for kova in eski_kovalar:
            for k, v in kova:
                idx = self._indeks(k)
                if self._kovalar[idx]:
                    self.cakisma_sayisi += 1
                self._kovalar[idx].append((k, v))

    def yuk_faktoru(self):
        return self._eleman_sayisi / self._kapasite if self._kapasite else 0.0

    def get(self, anahtar, varsayilan=None):
        kova = self._kovalar[self._indeks(anahtar)]
        for k, v in kova:
            if k == anahtar:
                return v
        return varsayilan

    def __getitem__(self, anahtar):
        kova = self._kovalar[self._indeks(anahtar)]
        for k, v in kova:
            if k == anahtar:
                return v
        raise KeyError(anahtar)

    def __setitem__(self, anahtar, deger):
        idx = self._indeks(anahtar)
        kova = self._kovalar[idx]
        for i, (k, _v) in enumerate(kova):
            if k == anahtar:
                kova[i] = (anahtar, deger)
                return
        if kova:
            self.cakisma_sayisi += 1
        kova.append((anahtar, deger))
        self._eleman_sayisi += 1
        if self.yuk_faktoru() > self._max_yuk:
            self._yeniden_boyutlandir(self._kapasite * 2)

    def __contains__(self, anahtar):
        kova = self._kovalar[self._indeks(anahtar)]
        return any(k == anahtar for k, _v in kova)

    def pop(self, anahtar, varsayilan=None):
        kova = self._kovalar[self._indeks(anahtar)]
        for i, (k, v) in enumerate(kova):
            if k == anahtar:
                kova.pop(i)
                self._eleman_sayisi -= 1
                return v
        return varsayilan

    def clear(self):
        self._kapasite = self._baslangic_kapasite
        self._kovalar = [[] for _ in range(self._kapasite)]
        self._eleman_sayisi = 0
        self.cakisma_sayisi = 0

    def keys(self):
        return [k for kova in self._kovalar for k, _v in kova]

    def values(self):
        return [v for kova in self._kovalar for _k, v in kova]

    def items(self):
        return [(k, v) for kova in self._kovalar for k, v in kova]

    def istatistik(self):
        dolu_kova = sum(1 for kova in self._kovalar if kova)
        en_uzun_zincir = max((len(kova) for kova in self._kovalar), default=0)
        return {
            "kapasite": self._kapasite,
            "eleman": self._eleman_sayisi,
            "yuk_faktoru": round(self.yuk_faktoru(), 3),
            "dolu_kova": dolu_kova,
            "cakisma": self.cakisma_sayisi,
            "en_uzun_zincir": en_uzun_zincir,
            "rehash": self.yeniden_boyutlandirma_sayisi,
        }

    def __len__(self):
        return self._eleman_sayisi


# 3c. O(1) LRU Onbellek (Kendi HashTablosu + CiftYonluBagliListe)
class LRUKombinOnbellegi:
    def __init__(self, kapasite=KOMBIN_ONBELLEK_KAPASITE):
        self.kapasite = kapasite
        self._veri = HashTablosu(baslangic_kapasite=max(8, kapasite))
        self._liste = CiftYonluBagliListe()
        self.isabet = 0
        self.iska = 0

    def get(self, anahtar):
        dugum = self._veri.get(anahtar)
        if dugum is None:
            self.iska += 1
            return None
        self.isabet += 1
        self._liste.sona_tasi(dugum)
        return dugum.deger

    def koy(self, anahtar, deger):
        mevcut = self._veri.get(anahtar)
        if mevcut is not None:
            mevcut.deger = deger
            self._liste.sona_tasi(mevcut)
            return
        dugum = self._liste.sona_ekle(anahtar, deger)
        self._veri[anahtar] = dugum
        if len(self._veri) > self.kapasite:
            eski = self._liste.bastan_cikar()
            if eski is not None:
                self._veri.pop(eski.anahtar)

    def temizle(self):
        self._veri.clear()
        self._liste.temizle()

    def istatistik(self):
        toplam = self.isabet + self.iska
        oran = (self.isabet / toplam * 100.0) if toplam else 0.0
        return self.isabet, self.iska, oran

    def hash_istatistik(self):
        return self._veri.istatistik()


# 4. Siralama algoritmalari
def merge_sort_sirala(liste):
    if len(liste) <= 1:
        return liste
    orta = len(liste) // 2
    sol = merge_sort_sirala(liste[:orta])
    sag = merge_sort_sirala(liste[orta:])
    return _birlestir(sol, sag)


def _birlestir(sol, sag):
    sonuc = []
    i = j = 0
    while i < len(sol) and j < len(sag):
        if metni_normalize_et(sol[i]) <= metni_normalize_et(sag[j]):
            sonuc.append(sol[i])
            i += 1
        else:
            sonuc.append(sag[j])
            j += 1
    sonuc.extend(sol[i:])
    sonuc.extend(sag[j:])
    return sonuc


def selection_sort_normalize(liste):
    arr = list(liste)
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if metni_normalize_et(arr[j]) < metni_normalize_et(arr[min_idx]):
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


def insertion_sort_normalize(liste):
    arr = list(liste)
    for i in range(1, len(arr)):
        anahtar = arr[i]
        anahtar_norm = metni_normalize_et(anahtar)
        j = i - 1
        while j >= 0 and metni_normalize_et(arr[j]) > anahtar_norm:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = anahtar
    return arr


def binary_search_adim(sirali_liste, hedef):
    """Siralanmis listede O(log n) ikili arama; (indeks, adim_sayisi) doner."""
    hedef_norm = metni_normalize_et(hedef)
    sol, sag = 0, len(sirali_liste) - 1
    adim = 0
    while sol <= sag:
        adim += 1
        orta = (sol + sag) // 2
        deger = metni_normalize_et(sirali_liste[orta])
        if deger == hedef_norm:
            return orta, adim
        if deger < hedef_norm:
            sol = orta + 1
        else:
            sag = orta - 1
    return -1, adim


# 4b. Bounded LRU normalizasyon onbellegi
_NORMALIZE_TABLOSU = str.maketrans({
    "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
    "ü": "u", "Ü": "u", "ö": "o", "Ö": "o",
    "ç": "c", "Ç": "c", "ı": "i", "İ": "i",
})
_NORMALIZE_LIMIT = 4096
_NORMALIZE_ONBELLEK = OrderedDict()


def metni_normalize_et(metin):
    cached = _NORMALIZE_ONBELLEK.get(metin)
    if cached is not None:
        _NORMALIZE_ONBELLEK.move_to_end(metin)
        return cached
    sonuc = metin.translate(_NORMALIZE_TABLOSU).lower()
    _NORMALIZE_ONBELLEK[metin] = sonuc
    if len(_NORMALIZE_ONBELLEK) > _NORMALIZE_LIMIT:
        _NORMALIZE_ONBELLEK.popitem(last=False)
    return sonuc


# 4c. Hollanda Bayragi Algoritmasi (3-Way Partitioning) - O(n) zaman, O(1) ek bellek
def hollanda_bayragi_bolumle(ogeler, siniflandir):
    """siniflandir(oge) -> 0 (dusuk/az), 1 (orta/normal), 2 (yuksek/cok)."""
    arr = list(ogeler)
    dusuk, orta, yuksek = 0, 0, len(arr) - 1
    while orta <= yuksek:
        sinif = siniflandir(arr[orta])
        if sinif == 0:
            arr[dusuk], arr[orta] = arr[orta], arr[dusuk]
            dusuk += 1
            orta += 1
        elif sinif == 1:
            orta += 1
        else:
            arr[orta], arr[yuksek] = arr[yuksek], arr[orta]
            yuksek -= 1
    return arr, (dusuk, yuksek + 1)


# 4d. Bloom Filter (Olasiliksal uyelik testi: kesinlikle yok / muhtemelen var)
class BloomFiltresi:
    def __init__(self, boyut=512, hash_sayisi=4):
        self.boyut = max(64, int(boyut))
        self.hash_sayisi = max(1, int(hash_sayisi))
        self._bitler = bytearray((self.boyut + 7) // 8)
        self.eklenen_sayisi = 0

    def _indeksler(self, metin):
        veri = metni_normalize_et(metin).encode("utf-8")
        h1 = zlib.crc32(veri) & 0xFFFFFFFF
        h2 = int.from_bytes(hashlib.blake2b(veri, digest_size=8).digest(), "big") | 1
        for i in range(self.hash_sayisi):
            yield (h1 + i * h2) % self.boyut

    def _bit_ayarla(self, idx):
        self._bitler[idx >> 3] |= 1 << (idx & 7)

    def _bit_oku(self, idx):
        return bool(self._bitler[idx >> 3] & (1 << (idx & 7)))

    def ekle(self, metin):
        for idx in self._indeksler(metin):
            self._bit_ayarla(idx)
        self.eklenen_sayisi += 1

    def olabilir_mi(self, metin):
        return all(self._bit_oku(idx) for idx in self._indeksler(metin))

    def temizle(self):
        self._bitler = bytearray((self.boyut + 7) // 8)
        self.eklenen_sayisi = 0

    def doluluk_orani(self):
        dolu = sum(bin(b).count("1") for b in self._bitler)
        return dolu / self.boyut

    def tahmini_yanlis_pozitif_orani(self):
        m, k, n = self.boyut, self.hash_sayisi, self.eklenen_sayisi
        if n == 0:
            return 0.0
        return (1.0 - math.exp(-k * n / m)) ** k

    def istatistik(self):
        return {
            "boyut_bit": self.boyut,
            "hash_sayisi": self.hash_sayisi,
            "eklenen": self.eklenen_sayisi,
            "doluluk_yuzde": round(self.doluluk_orani() * 100.0, 2),
            "tahmini_fp_yuzde": round(self.tahmini_yanlis_pozitif_orani() * 100.0, 3),
        }


# 4e. Huffman Sikistirma (kayit verisi sikistirma demosu)
class _HuffmanDugum:
    def __init__(self, frekans, karakter=None, sol=None, sag=None):
        self.frekans = frekans
        self.karakter = karakter
        self.sol = sol
        self.sag = sag


def huffman_sikistir(metin):
    orijinal_bayt = len(metin.encode("utf-8"))
    if not metin:
        return {
            "bit_metni": "",
            "kod_tablosu": {},
            "orijinal_bayt": 0,
            "sikistirilmis_bayt": 0,
            "sikistirilmis_bit": 0,
            "oran_yuzde": 0.0,
        }
    frekans = {}
    for ch in metin:
        frekans[ch] = frekans.get(ch, 0) + 1

    if len(frekans) == 1:
        tek = next(iter(frekans))
        kod_tablosu = {tek: "0"}
        bit_metni = "0" * len(metin)
    else:
        sayac = 0
        yigin = []
        for ch, f in frekans.items():
            heapq.heappush(yigin, (f, sayac, _HuffmanDugum(f, karakter=ch)))
            sayac += 1
        while len(yigin) > 1:
            f1, _, d1 = heapq.heappop(yigin)
            f2, _, d2 = heapq.heappop(yigin)
            ust = _HuffmanDugum(f1 + f2, sol=d1, sag=d2)
            heapq.heappush(yigin, (ust.frekans, sayac, ust))
            sayac += 1
        kok = yigin[0][2]
        kod_tablosu = {}

        def _gez(dugum, kod):
            if dugum.karakter is not None:
                kod_tablosu[dugum.karakter] = kod
                return
            _gez(dugum.sol, kod + "0")
            _gez(dugum.sag, kod + "1")

        _gez(kok, "")
        bit_metni = "".join(kod_tablosu[ch] for ch in metin)

    sikistirilmis_bit = len(bit_metni)
    sikistirilmis_bayt = (sikistirilmis_bit + 7) // 8
    oran_yuzde = (1.0 - sikistirilmis_bayt / orijinal_bayt) * 100.0 if orijinal_bayt else 0.0
    return {
        "bit_metni": bit_metni,
        "kod_tablosu": kod_tablosu,
        "orijinal_bayt": orijinal_bayt,
        "sikistirilmis_bayt": sikistirilmis_bayt,
        "sikistirilmis_bit": sikistirilmis_bit,
        "oran_yuzde": round(oran_yuzde, 2),
    }


def huffman_coz(bit_metni, kod_tablosu):
    if not bit_metni or not kod_tablosu:
        return ""
    ters = {kod: ch for ch, kod in kod_tablosu.items()}
    sonuc = []
    tampon = ""
    for bit in bit_metni:
        tampon += bit
        if tampon in ters:
            sonuc.append(ters[tampon])
            tampon = ""
    return "".join(sonuc)
