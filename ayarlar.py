import os

# ---- AYARLAR: sehir, esik ve limitler buradan degistirilir ----
SEHIR_ADI = "Erzurum"
ENLEM = 39.9334
BOYLAM = 41.2766
SICAKLIK_ESIGI = 15.0          # bu degerin altinda hava "soguk" sayilir
VARSAYILAN_SICAKLIK = 12.0     # hava servisine ulasilamazsa kullanilir
ISTEK_ZAMAN_ASIMI = 8          # saniye
GERI_AL_LIMITI = 50            # geri alinabilecek en fazla islem sayisi
HAVA_ONBELLEK_TTL_SN = 600     # 10 dakika TTL (cache-aside)
KOMBIN_ONBELLEK_KAPASITE = 32  # LRU kapasitesi
KAYIT_DOSYASI = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "gardirop_verisi.json"
)
ATIF_BAGLANTISI = "https://open-meteo.com/"

HAVA_SOGUK = "Soguk_Hava"
HAVA_SICAK = "Sicak_Hava"
