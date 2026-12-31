# Akıllı Gardırop ve Kombin Öneri Sistemi

Erzurum’daki anlık sıcaklığa göre gardıroptaki parçalardan kombin öneren, yerel bilgisayarda çalışan web uygulaması. Veri Yapıları dersi için hazırlandı.

## Kurulum ve çalıştırma

Python 3 gerekir.

    pip install -r requirements.txt
    python web.py

Tarayıcıda http://127.0.0.1:8765 açılır. Kapatmak için terminalde Ctrl+C.

## Kullanım

1. Ortamı (Okul ya da Spor) seçip “Kombin öner”e bas.
2. Parça eklemek için adını yaz, mevsim ve tür seç, “Ekle”ye bas. Silmek için “Çıkar”.
3. Kirli parçanın adını yazıp “Yıkamaya at”a bas. “İlkini al” kuyruğun başındakini, “Seçileni al” adını yazdığın parçayı çıkarır.
4. Giydiğin parça için “Bunu giydim”e bas; sonraki önerilerde geriye düşer.
5. “Geri al” ve “İleri al” son işlemler içindir.
6. Sıcaklığı güncellemek için “Yenile”ye bas.

## Testler

    python test_gardirop.py

46 testin hepsi geçmelidir.

## Dosyalar

- web.py, sayfa.py: yerel sunucu ve sayfa
- arayuz.py: uygulama mantığı
- gardirop.py: öneri, kayıt, uyum grafı
- veri_yapilari.py: veri yapıları ve algoritmalar
- hava_servisi.py, ayarlar.py: sıcaklık servisi ve ayarlar
- smart_wardrobe_filtreli.py: başlatıcı

## Sınırlar

Yağış ve rüzgâr hesaba katılmaz. Sıcaklık yalnızca açılışta ve “Yenile” ile alınır. Mobil sürüm yoktur. Erişilebilirlik axe-core ile otomatik tarandı; ekran okuyucuyla ve gerçek kullanıcılarla denenmedi. Kullanıcıya sağladığı fayda henüz ölçülmedi (plan: `KULLANICI_TESTI.md`).

## Lisans

MIT, ayrıntı `LICENSE` dosyasında.

Hava verisi: [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
