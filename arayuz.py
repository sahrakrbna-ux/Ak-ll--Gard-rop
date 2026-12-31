from ayarlar import *
from veri_yapilari import *
from hava_servisi import *
from hava_servisi import _HAVA_ONBELLEK
from gardirop import *
from gardirop import _grup_dugumunu_bul

END = "end"


class Deger:
    """Metin ve secim degiskenlerini tutar."""
    def __init__(self, v=""):
        self.v = v

    def get(self, *_):
        return self.v

    def set(self, v):
        self.v = v

    def delete(self, *_):
        self.v = ""

    def insert(self, _konum, yazi):
        self.v += yazi


class Metin:
    """Cikti metni tamponu."""
    def __init__(self):
        self.v = ""

    def get(self, *_):
        return self.v

    def delete(self, *_):
        self.v = ""

    def insert(self, _konum, yazi):
        self.v += yazi


class Onay:
    """Onay ve uyari arayuzu."""
    onayli, soru = False, None

    def askyesno(self, _baslik, soru, **_):
        if not self.onayli:
            self.soru = soru
        return self.onayli

    def showwarning(self, _baslik, yazi, **_):
        self.soru = None
        print(yazi)


messagebox = Onay()


# 9. Uygulama mantigi (Web arayuzu icin temel sinif)
class GardiropUygulamasi:
    def __init__(self, ana_pencere=None):
        self.pencere = ana_pencere

        kayitli_agac, kayitli_kuyruk, self.baslangic_mesaji = kayittan_yukle()
        self.agac_koku = (
            gardirop_agacini_olustur() if kayitli_agac is None else kayitli_agac
        )
        self.islem_yigini = IslemYigini()
        self.ileri_yigin = IslemYigini()
        self.yikama_kuyrugu = IslemKuyrugu()
        self.yikama_kuyrugu.yeniden_kur(kayitli_kuyruk or [])
        self.kombin_onbellegi = LRUKombinOnbellegi(KOMBIN_ONBELLEK_KAPASITE)
        self.agac_surumu = 1
        self.kayit_uyarildi = False
        self.yenileniyor = False
        self.giyim_gecmisi = gecmisi_oku()
        self.oneri_sirasi = 0
        self.gardirop_liste = benzersiz_adlar(
            tum_parcalari_topla(self.agac_koku)
        )
        self.parca_indeksi = ParcaIndeksi(self.agac_koku)
        self.uyum_grafi = uyum_grafini_olustur(self.agac_koku)
        self.bloom_filtresi = bloom_filtresi_kur(self.agac_koku)

        self.sicaklik_degiskeni = Deger("Hava durumu alınıyor...")
        self.ortam_degiskeni = Deger("Okul")
        self.grup_degiskeni = Deger()
        self.parca_girdisi = Deger()
        self.mevsim_degiskeni = Deger("yok")
        self.tur_degiskeni = Deger("yok")
        self.sonuc_alani = Metin()

        self.sicaklik_gostergesini_guncelle(zorla=False)
        self.grup_seceneklerini_guncelle()
        if self.baslangic_mesaji:
            self.kiyafet_listesini_goster(self.baslangic_mesaji)

    def indeksleri_yenile(self):
        self.parca_indeksi.yeniden_kur(self.agac_koku)
        self.uyum_grafi = uyum_grafini_olustur(self.agac_koku)
        self.bloom_filtresi = bloom_filtresi_kur(self.agac_koku)

    def durum_degisti(self):
        # agac_surumu cache anahtarinda oldugu icin eski surumler zaten miss uretir;
        # LRU sinirina ulastiginda en eski kayitlar otomatik cikarilir.
        self.agac_surumu += 1
        self.indeksleri_yenile()
        self.kaydet()

    def kaydet(self):
        if kaydet_dosyaya(self.agac_koku, self.yikama_kuyrugu.listele(),
                          self.giyim_gecmisi):
            return
        if not self.kayit_uyarildi:
            self.kayit_uyarildi = True
            messagebox.showwarning(
                "Kayıt", "Değişiklikler dosyaya kaydedilemedi.",
                parent=self.pencere
            )

    def aktif_hava_ve_ortam(self):
        hedef_hava = (
            HAVA_SOGUK if self.guncel_sicaklik < SICAKLIK_ESIGI else HAVA_SICAK
        )
        return hedef_hava, self.ortam_degiskeni.get()

    def grup_seceneklerini_guncelle(self):
        hedef_hava, hedef_ortam = self.aktif_hava_ve_ortam()
        gruplar = grup_adlarini_getir(self.agac_koku, hedef_hava, hedef_ortam)
        self.grup_degiskeni.set(gruplar[0] if gruplar else "")
        self.kiyafet_listesini_goster()

    def _grup_secildi(self, deger):
        self.grup_degiskeni.set(deger)
        self.kiyafet_listesini_goster()

    def sicaklik_gostergesini_guncelle(self, zorla=False, sonuc=None):
        sicaklik, onbellekten = sonuc or hava_sicakligini_getir(zorla=zorla)
        if sicaklik is None:
            self.guncel_sicaklik = VARSAYILAN_SICAKLIK
            metin = (
                f"Konum: {SEHIR_ADI} | Hava durumu alınamadı "
                f"(varsayılan: {VARSAYILAN_SICAKLIK} C)"
            )
        else:
            self.guncel_sicaklik = sicaklik
            if _HAVA_ONBELLEK["bayat"]:
                etiket = " [Son bilinen değer - bağlantı yok]"
            else:
                etiket = " [TTL Cache]" if onbellekten else " [Canlı]"
            metin = f"Konum: {SEHIR_ADI} | Anlık Sıcaklık: {sicaklik} C{etiket}"
        self.sicaklik_degiskeni.set(metin)

    def hava_yenile(self):
        self.sicaklik_degiskeni.set("Hava durumu yenileniyor...")
        self.yenileniyor = True
        try:
            sonuc = hava_sicakligini_getir(zorla=True)
            self.sicaklik_gostergesini_guncelle(sonuc=sonuc)
            self.oneri_sirasi = 0
            self.grup_seceneklerini_guncelle()
            aktif_hava, _ = self.aktif_hava_ve_ortam()
            self.kiyafet_listesini_goster(
                f"Hava durumu yenilendi (aktif hava: {aktif_hava})."
            )
        finally:
            self.yenileniyor = False

    def mevsim_grubu(self, hava):
        aktif_hava, ortam = self.aktif_hava_ve_ortam()
        aktif_gruplar = grup_adlarini_getir(self.agac_koku, aktif_hava, ortam)
        sira = aktif_gruplar.index(self.grup_degiskeni.get())
        return grup_adlarini_getir(self.agac_koku, hava, ortam)[sira]

    def kiyafet_listesini_goster(self, bilgi_mesaji=None):
        self.sonuc_alani.delete("1.0", END)
        aktif_hava, hedef_ortam = self.aktif_hava_ve_ortam()
        self.sonuc_alani.insert(
            END, f"KIYAFETLER ({hedef_ortam} | {self.grup_degiskeni.get()})\n"
        )
        self.sonuc_alani.insert(END, "=" * 56 + "\n")
        for hava, mevsim in ((HAVA_SOGUK, "KIŞLIK"), (HAVA_SICAK, "YAZLIK")):
            grup = self.mevsim_grubu(hava)
            grup_dugumu = _grup_dugumunu_bul(self.agac_koku, hava, hedef_ortam, grup)
            bugun = "  <- bugünkü hava" if hava == aktif_hava else ""
            self.sonuc_alani.insert(END, f"{mevsim} ({grup}){bugun}\n")
            if grup_dugumu and grup_dugumu.cocuklar:
                for sira, parca in enumerate(grup_dugumu.cocuklar, start=1):
                    self.sonuc_alani.insert(
                        END,
                        f"  {sira}. {parca.ad} [{TUR_ADLARI.get(parca.tur, 'Aksesuar')}]\n"
                    )
            else:
                self.sonuc_alani.insert(END, "  (Liste boş)\n")
        if bilgi_mesaji:
            self.sonuc_alani.insert(END, f"\n{bilgi_mesaji}\n")

    def tum_gardirop_listesini_goster(
        self, parca_listesi, bilgi_mesaji=None, baslik="GARDIROPTAKİ TÜM KIYAFETLER"
    ):
        self.sonuc_alani.delete("1.0", END)
        self.sonuc_alani.insert(END, f"{baslik}\n" + "=" * 56 + "\n")
        if parca_listesi:
            for sira, parca in enumerate(parca_listesi, start=1):
                self.sonuc_alani.insert(END, f"  {sira}. {parca}\n")
        else:
            self.sonuc_alani.insert(END, "  (Liste boş)\n")
        if bilgi_mesaji:
            self.sonuc_alani.insert(END, f"\n{bilgi_mesaji}\n")

    def yikama_listesini_goster(self, bilgi_mesaji=None):
        self.sonuc_alani.delete("1.0", END)
        self.sonuc_alani.insert(END, "Yıkanacaklar\n" + "=" * 56 + "\n")
        yikanacaklar = self.yikama_kuyrugu.listele()
        if yikanacaklar:
            for sira, parca in enumerate(yikanacaklar, start=1):
                self.sonuc_alani.insert(END, f"  {sira}. {parca}\n")
        else:
            self.sonuc_alani.insert(END, "  (Liste boş)\n")
        if bilgi_mesaji:
            self.sonuc_alani.insert(END, f"\n{bilgi_mesaji}\n")

    def parca_ekle_olayi(self):
        parca_adi = self.parca_girdisi.get().strip()
        if not parca_adi:
            return
        mevsim = self.mevsim_degiskeni.get()
        if mevsim not in MEVSIM_HAVALARI:
            self.kiyafet_listesini_goster("Önce mevsim seç: Yazlık, Kışlık veya İkisi de.")
            return
        tur = self.tur_degiskeni.get()
        if tur not in TUR_ADLARI:
            self.kiyafet_listesini_goster("Önce tür seç.")
            return
        ortam = self.ortam_degiskeni.get()
        parca_norm = metni_normalize_et(parca_adi)
        hedefler = [
            (hava, self.mevsim_grubu(hava))
            for hava in MEVSIM_HAVALARI[mevsim]
            if parca_norm not in [
                metni_normalize_et(c.ad)
                for c in _grup_dugumunu_bul(
                    self.agac_koku, hava, ortam, self.mevsim_grubu(hava)
                ).cocuklar
            ]
        ]
        if not hedefler:
            self.kiyafet_listesini_goster(f"'{parca_adi}' zaten listede var.")
            return
        for hava, _ in hedefler:
            if not parca_havaya_uygun_mu(parca_adi, hava):
                hava_metni = "soğuk" if hava == HAVA_SOGUK else "sıcak"
                if not messagebox.askyesno(
                    "Emin misin?",
                    f"'{parca_adi}' genelde {hava_metni} havada giyilmez. Yine de eklensin mi?",
                    parent=self.pencere
                ):
                    return
        for hava, grup in hedefler:
            parca_ekle(self.agac_koku, hava, ortam, grup, parca_adi, tur=tur)
        onceki_gardirop = list(self.gardirop_liste)
        self.gardirop_liste = [
            p for p in self.gardirop_liste if metni_normalize_et(p) != parca_norm
        ] + [parca_adi]
        self.islem_yigini.ekle({
            "tur": "ekle", "ortam": ortam, "hedefler": hedefler,
            "parca": parca_adi, "parca_turu": tur,
            "onceki_gardirop": onceki_gardirop,
            "yeni_gardirop": list(self.gardirop_liste),
        })
        self.ileri_yigin.temizle()
        self.parca_girdisi.delete(0, END)
        self.mevsim_degiskeni.set("yok")
        self.tur_degiskeni.set("yok")
        self.oneri_sirasi = 0
        self.durum_degisti()
        self.kiyafet_listesini_goster(f"{parca_adi} parçası eklendi.")

    def parca_cikar_olayi(self):
        parca_adi = self.parca_girdisi.get().strip()
        if not parca_adi:
            return
        ortam = self.ortam_degiskeni.get()
        silinenler = []
        for hava in (HAVA_SOGUK, HAVA_SICAK):
            grup = self.mevsim_grubu(hava)
            sonuc = parca_cikar(self.agac_koku, hava, ortam, grup, parca_adi)
            if sonuc is not None:
                silinenler.append((hava, grup, sonuc[0], sonuc[1]))
        if not silinenler:
            self.kiyafet_listesini_goster(f"'{parca_adi}' listede bulunamadı.")
            return
        parca_adi = silinenler[0][3].ad
        onceki_gardirop = list(self.gardirop_liste)
        onceki_kuyruk = self.yikama_kuyrugu.listele()
        onceki_gecmis = dict(self.giyim_gecmisi)
        if gardiroptaki_adi_bul(self.agac_koku, parca_adi) is None:
            parca_norm = metni_normalize_et(parca_adi)
            self.gardirop_liste = [
                p for p in self.gardirop_liste if metni_normalize_et(p) != parca_norm
            ]
            self.yikama_kuyrugu.yeniden_kur(
                p for p in onceki_kuyruk if metni_normalize_et(p) != parca_norm
            )
            self.giyim_gecmisi.pop(parca_norm, None)
        self.islem_yigini.ekle({
            "tur": "cikar", "ortam": ortam, "silinenler": silinenler,
            "parca": parca_adi, "onceki_gardirop": onceki_gardirop,
            "yeni_gardirop": list(self.gardirop_liste),
            "onceki_kuyruk": onceki_kuyruk,
            "yeni_kuyruk": self.yikama_kuyrugu.listele(),
            "onceki_gecmis": onceki_gecmis,
            "yeni_gecmis": dict(self.giyim_gecmisi),
        })
        self.ileri_yigin.temizle()
        self.parca_girdisi.delete(0, END)
        self.durum_degisti()
        self.kiyafet_listesini_goster(f"[Stack] '{parca_adi}' çıkarıldı.")

    def gardiroptakileri_goster(self):
        self.tum_gardirop_listesini_goster(
            self.gardirop_liste,
            f"Toplam {len(self.gardirop_liste)} parça listelendi (mevcut düzen).",
            baslik="GARDIROPTAKİ TÜM KIYAFETLER"
        )

    def parcalari_sirala_olayi(self):
        onceki_gardirop = list(self.gardirop_liste)
        self.gardirop_liste = gardirop_tum_parcalarini_sirala(self.gardirop_liste)
        kiyas = siralama_algoritmalarini_kiyasla(onceki_gardirop)
        self.islem_yigini.ekle({
            "tur": "sirala_gardirop",
            "onceki_gardirop": onceki_gardirop,
            "yeni_gardirop": list(self.gardirop_liste),
        })
        self.ileri_yigin.temizle()
        kiyas_satiri = " | ".join(f"{ad}: {ms:.3f} ms" for ad, ms in kiyas)
        self.tum_gardirop_listesini_goster(
            self.gardirop_liste,
            f"[Merge Sort] {len(self.gardirop_liste)} parça sıralandı.\n[Kiyas] {kiyas_satiri}",
            baslik="GARDIROPTAKİ TÜM KIYAFETLER (SIRALI)"
        )

    def _islem_sonrasi_goster(self, tur, mesaj):
        if tur in ("yikama_ekle", "yikama_cikar"):
            self.yikama_listesini_goster(mesaj)
        elif tur == "sirala_gardirop":
            self.tum_gardirop_listesini_goster(
                self.gardirop_liste, mesaj, baslik="GARDIROPTAKİ TÜM KIYAFETLER"
            )
        else:
            self.kiyafet_listesini_goster(mesaj)

    def son_islemi_geri_al(self):
        islem = self.islem_yigini.cikar()
        if islem is None:
            self.kiyafet_listesini_goster("[Stack] Geri alınacak işlem yok.")
            return
        tur = islem["tur"]
        if tur == "ekle":
            for hava, grup in islem["hedefler"]:
                parca_cikar(self.agac_koku, hava, islem["ortam"], grup, islem["parca"])
            self.gardirop_liste = list(islem["onceki_gardirop"])
        elif tur == "cikar":
            for hava, grup, konum, dugum in islem["silinenler"]:
                _grup_dugumunu_bul(self.agac_koku, hava, islem["ortam"], grup).cocuklar.insert(konum, dugum)
            self.gardirop_liste = list(islem["onceki_gardirop"])
            self.yikama_kuyrugu.yeniden_kur(islem["onceki_kuyruk"])
            if "onceki_gecmis" in islem:
                self.giyim_gecmisi = dict(islem["onceki_gecmis"])
        elif tur == "giyim":
            self.giyim_gecmisi = dict(islem["onceki"])
        elif tur == "sirala_gardirop":
            self.gardirop_liste = list(islem["onceki_gardirop"])
        elif tur in ("yikama_ekle", "yikama_cikar"):
            self.yikama_kuyrugu.yeniden_kur(islem["onceki_kuyruk"])
        self.ileri_yigin.ekle(islem)
        self.durum_degisti()
        self._islem_sonrasi_goster(
            tur,
            f"[Stack Undo] Son işlem geri alındı. (Undo: {len(self.islem_yigini)} | Redo: {len(self.ileri_yigin)})",
        )

    def son_islemi_ileri_al(self):
        islem = self.ileri_yigin.cikar()
        if islem is None:
            self.kiyafet_listesini_goster("[Stack Redo] İleri alınacak işlem yok.")
            return
        tur = islem["tur"]
        if tur == "ekle":
            for hava, grup in islem["hedefler"]:
                parca_ekle(
                    self.agac_koku, hava, islem["ortam"], grup,
                    islem["parca"], tur=islem.get("parca_turu")
                )
            self.gardirop_liste = list(islem["yeni_gardirop"])
        elif tur == "cikar":
            for hava, grup, _konum, _dugum in islem["silinenler"]:
                parca_cikar(self.agac_koku, hava, islem["ortam"], grup, islem["parca"])
            self.gardirop_liste = list(islem["yeni_gardirop"])
            self.yikama_kuyrugu.yeniden_kur(islem["yeni_kuyruk"])
            if "yeni_gecmis" in islem:
                self.giyim_gecmisi = dict(islem["yeni_gecmis"])
        elif tur == "giyim":
            self.giyim_gecmisi = dict(islem["yeni"])
        elif tur == "sirala_gardirop":
            self.gardirop_liste = list(islem["yeni_gardirop"])
        elif tur in ("yikama_ekle", "yikama_cikar"):
            self.yikama_kuyrugu.yeniden_kur(islem["yeni_kuyruk"])
        self.islem_yigini.ekle(islem)
        self.durum_degisti()
        self._islem_sonrasi_goster(
            tur,
            f"[Stack Redo] İşlem ileri alındı. (Undo: {len(self.islem_yigini)} | Redo: {len(self.ileri_yigin)})",
        )

    def yikama_kuyruguna_ekle(self):
        parca_adi = self.parca_girdisi.get().strip()
        if not parca_adi:
            return
        kayitli_ad = self.parca_indeksi.kanonik_ad(parca_adi)
        if kayitli_ad is None:
            self.yikama_listesini_goster(f"'{parca_adi}' gardıropta yok.")
            return
        kuyruktakiler = {metni_normalize_et(p) for p in self.yikama_kuyrugu.listele()}
        if metni_normalize_et(kayitli_ad) in kuyruktakiler:
            self.yikama_listesini_goster(f"'{kayitli_ad}' zaten kuyrukta.")
            return
        onceki_kuyruk = self.yikama_kuyrugu.listele()
        self.yikama_kuyrugu.kuyruga_ekle(kayitli_ad)
        self.islem_yigini.ekle({
            "tur": "yikama_ekle", "parca": kayitli_ad,
            "onceki_kuyruk": onceki_kuyruk,
            "yeni_kuyruk": self.yikama_kuyrugu.listele(),
        })
        self.ileri_yigin.temizle()
        self.parca_girdisi.delete(0, END)
        self.durum_degisti()
        self.yikama_listesini_goster(f"[Queue] '{kayitli_ad}' eklendi.")

    def yikama_kuyrugundan_cikar(self):
        onceki_kuyruk = self.yikama_kuyrugu.listele()
        cikan = self.yikama_kuyrugu.siradan_cikar()
        if cikan is None:
            self.yikama_listesini_goster("[Queue] Liste boş.")
            return
        self.islem_yigini.ekle({
            "tur": "yikama_cikar", "parca": cikan,
            "onceki_kuyruk": onceki_kuyruk,
            "yeni_kuyruk": self.yikama_kuyrugu.listele(),
        })
        self.ileri_yigin.temizle()
        self.durum_degisti()
        self.yikama_listesini_goster(f"[Queue FIFO] '{cikan}' çıkarıldı.")

    def secileni_temizle(self):
        hedef = metni_normalize_et(self.parca_girdisi.get().strip())
        onceki = self.yikama_kuyrugu.listele()
        kalan = [p for p in onceki if metni_normalize_et(p) != hedef]
        if len(kalan) == len(onceki):
            self.yikama_listesini_goster("Temizlenen parçanın adını yaz; kuyrukta olmalı.")
            return
        self.yikama_kuyrugu.yeniden_kur(kalan)
        self.islem_yigini.ekle({
            "tur": "yikama_cikar",
            "onceki_kuyruk": onceki,
            "yeni_kuyruk": list(kalan),
        })
        self.ileri_yigin.temizle()
        self.parca_girdisi.delete(0, END)
        self.durum_degisti()
        self.yikama_listesini_goster("Seçilen parça temizlendi.")

    def giydim(self):
        ad = self.parca_indeksi.kanonik_ad(self.parca_girdisi.get().strip())
        if ad is None:
            self.kiyafet_listesini_goster("Giydiğin parçanın adını yaz.")
            return
        onceki = dict(self.giyim_gecmisi)
        sira = max(self.giyim_gecmisi.values(), default=0) + 1
        self.giyim_gecmisi[metni_normalize_et(ad)] = sira
        self.islem_yigini.ekle({
            "tur": "giyim", "onceki": onceki, "yeni": dict(self.giyim_gecmisi)
        })
        self.ileri_yigin.temizle()
        self.parca_girdisi.delete(0, END)
        self.oneri_sirasi = 0
        self.durum_degisti()
        self.kiyafet_listesini_goster(f"'{ad}' giyildi olarak kaydedildi.")

    def uyumlu_parcalari_goster(self):
        secilen = self.parca_girdisi.get().strip()
        if not secilen:
            self.kiyafet_listesini_goster("Uyumlu parçaları görmek için bir parça adı yaz (veya seç).")
            return
        kanonik = self.uyum_grafi.kanonik_ad(secilen)
        if kanonik is None:
            self.kiyafet_listesini_goster(f"'{secilen}' graf içinde bulunamadı.")
            return
        yikamadakiler = {metni_normalize_et(p) for p in self.yikama_kuyrugu.listele()}
        sonuclar = self.uyum_grafi.bfs_uyumlu_bul(kanonik, min_skor=6, max_derinlik=2)
        self.sonuc_alani.delete("1.0", END)
        istat = self.uyum_grafi.istatistik()
        self.sonuc_alani.insert(END, f"UYUMLU PARÇALAR (Graf BFS): {kanonik}\n" + "=" * 56 + "\n")
        self.sonuc_alani.insert(END, f"Graf: {istat['dugum']} düğüm / {istat['kenar']} kenar\n")
        if not sonuclar:
            self.sonuc_alani.insert(END, "  Uygun komşu bulunamadı.\n")
            return
        for ad, tur, skor, derinlik in sonuclar:
            etiket = " (yıkamada)" if metni_normalize_et(ad) in yikamadakiler else ""
            tur_yazi = TUR_ADLARI.get(tur, "Aksesuar")
            self.sonuc_alani.insert(
                END, f"  [{derinlik}. adım | skor {skor}/10] {ad} ({tur_yazi}){etiket}\n"
            )

    def kombinleri_goster(self):
        self.sonuc_alani.delete("1.0", END)
        hedef_hava, hedef_ortam = self.aktif_hava_ve_ortam()
        kuyruk_liste = self.yikama_kuyrugu.listele()
        yikamadakiler = {metni_normalize_et(p) for p in kuyruk_liste}

        anahtar = (self.agac_surumu, hedef_hava, hedef_ortam, frozenset(yikamadakiler))
        sonuclar = self.kombin_onbellegi.get(anahtar)
        kaynak = "LRU Hit"
        if sonuclar is None:
            kaynak = "DFS Miss"
            sonuclar = gruplanmis_kombinleri_bul(
                self.agac_koku, hedef_hava, hedef_ortam, yikamadakiler=yikamadakiler
            )
            self.kombin_onbellegi.koy(anahtar, sonuclar)

        isabet, iska, oran = self.kombin_onbellegi.istatistik()
        self.sonuc_alani.insert(
            END, f"Sistem kararı: {hedef_hava} | Ortam: {hedef_ortam} | {kaynak}\n"
        )
        self.sonuc_alani.insert(
            END, f"LRU Cache: {isabet} hit / {iska} miss (%{oran:.1f}) | v{self.agac_surumu}\n"
        )
        self.sonuc_alani.insert(END, "=" * 56 + "\n\n")

        if sonuclar:
            for grup in sonuclar:
                self.sonuc_alani.insert(END, f"{grup['grup_adi']}\n" + "-" * 38 + "\n")
                for tur, baslik in TUR_ADLARI.items():
                    adaylar = [d.ad for d in reversed(grup["parcalar"]) if d.tur == tur]
                    adaylar = oncelik_sirasi(adaylar, self.giyim_gecmisi)
                    secilen = adaylar[self.oneri_sirasi % len(adaylar)] if adaylar else "-"
                    self.sonuc_alani.insert(END, f"  {baslik}: {secilen}\n")
                self.sonuc_alani.insert(END, "\n")
            self.oneri_sirasi += 1
        else:
            self.sonuc_alani.insert(END, "Seçilen kriterlere uygun kombin bulunamadı.\n")

        kademe = sicaklik_kademesi(self.guncel_sicaklik)
        aksesuar = [a for a in AKSESUARLAR[kademe] if metni_normalize_et(a) not in yikamadakiler]
        self.sonuc_alani.insert(END, f"Hava: {kademe} | Aksesuar: {', '.join(aksesuar)}\n")

        if yikamadakiler:
            self.sonuc_alani.insert(
                END, "Yıkamada olduğu için önerilmeyenler: " + ", ".join(kuyruk_liste) + "\n"
            )
