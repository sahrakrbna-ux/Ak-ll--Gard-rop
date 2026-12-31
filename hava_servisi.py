import time

import requests

from ayarlar import *

# 5. Hava durumu (TTL + stale fallback)
_HAVA_ONBELLEK = {"sicaklik": None, "zaman": 0.0, "bayat": False}


def hava_sicakligini_getir(zorla=False):
    simdi = time.monotonic()
    if (
        not zorla
        and _HAVA_ONBELLEK["sicaklik"] is not None
        and (simdi - _HAVA_ONBELLEK["zaman"]) < HAVA_ONBELLEK_TTL_SN
    ):
        return _HAVA_ONBELLEK["sicaklik"], True

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={ENLEM}&longitude={BOYLAM}"
        "&current=temperature_2m"
    )
    try:
        yanit = requests.get(url, timeout=ISTEK_ZAMAN_ASIMI)
        yanit.raise_for_status()
        veri = yanit.json()
        sicaklik = float(veri["current"]["temperature_2m"])
        _HAVA_ONBELLEK["sicaklik"] = sicaklik
        _HAVA_ONBELLEK["zaman"] = simdi
        _HAVA_ONBELLEK["bayat"] = False
        return sicaklik, False
    except (requests.RequestException, KeyError, ValueError, TypeError) as hata:
        print("Hava durumu alinamadi:", hata)
        if _HAVA_ONBELLEK["sicaklik"] is not None:
            _HAVA_ONBELLEK["bayat"] = True
            return _HAVA_ONBELLEK["sicaklik"], True
        return None, False
