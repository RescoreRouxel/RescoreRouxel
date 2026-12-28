"""Yatayda kesintisiz tekrar eden mor duman resmi üretir."""
import base64
import io
from functools import lru_cache

import numpy as np
from PIL import Image

EN, BOY = 840, 252


def gurultu(rng, kareler):
    """Kenarları birleşen, giderek incelen gürültü katmanları."""
    toplam = np.zeros((BOY, EN))
    for i in range(6):
        nx, ny = kareler * 2**i, max(2, kareler * 2**i // 2)
        izgara = rng.random((ny + 1, nx))
        genis = np.concatenate([izgara[:, -2:], izgara, izgara[:, :2]], axis=1).astype("float32")
        adim = EN / nx
        resim = Image.fromarray(genis).resize((round(EN + 4 * adim), BOY), Image.BICUBIC)
        sol = round(2 * adim)
        toplam += np.asarray(resim)[:, sol : sol + EN] * 0.55**i
    return (toplam - toplam.min()) / (toplam.max() - toplam.min())


@lru_cache(maxsize=1)
def duman():
    rng = np.random.default_rng(12)
    y, x = np.mgrid[0:BOY, 0:EN]
    kx = (gurultu(rng, 3) - 0.5) * 200
    ky = (gurultu(rng, 3) - 0.5) * 110
    yogun = gurultu(rng, 4)[np.clip(y + ky, 0, BOY - 1).astype(int), (x + kx).astype(int) % EN]
    yogun = np.clip((yogun - 0.36) / 0.5, 0, 1) ** 1.4
    renkler = [(0, (13, 10, 20)), (0.4, (62, 24, 112)), (0.75, (132, 62, 214)), (1, (172, 92, 246))]
    yerler = [r[0] for r in renkler]
    rgb = np.stack([np.interp(yogun, yerler, [r[1][k] for r in renkler]) for k in range(3)], axis=-1)
    dosya = io.BytesIO()
    Image.fromarray(rgb.astype("uint8")).save(dosya, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(dosya.getvalue()).decode()
