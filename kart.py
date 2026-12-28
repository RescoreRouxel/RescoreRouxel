"""Discord durumunu ve çalan şarkıyı çekip template.svg içine yazar."""
import base64
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from html import escape
from pathlib import Path

from duman import duman

KLASOR = Path(__file__).parent
DISCORD_ID = "382598495598542851"
DURUMLAR = {
    "online": ("Çevrimiçi", "#57C785"),
    "idle": ("Boşta", "#E8B04B"),
    "dnd": ("Meşgul", "#F0605B"),
    "offline": ("Çevrimdışı", "#8B8298"),
}
# Sadece bunlar gösterilir, oyunlar ve özel durum yazısı karta girmez.
PROGRAMLAR = ("Unity", "Visual Studio", "Cursor", "PyCharm", "Blender", "Godot")


def indir(adres):
    istek = urllib.request.Request(adres, headers={"User-Agent": "RescoreRouxel"})
    with urllib.request.urlopen(istek, timeout=20) as cevap:
        return cevap.read()


@lru_cache(maxsize=8)
def resim(adres):
    return base64.b64encode(indir(adres)).decode()


def kisalt(metin, sinir):
    return escape(metin if len(metin) <= sinir else metin[: sinir - 1].rstrip() + "…")


def profil_resmi(kisi):
    if not kisi["avatar"]:
        return ""
    veri = resim(f"https://cdn.discordapp.com/avatars/{DISCORD_ID}/{kisi['avatar']}.png?size=128")
    return (
        '<image x="47" y="337" width="46" height="46" clip-path="url(#pp)" '
        f'xlink:href="data:image/png;base64,{veri}"/>'
    )


def discord_satiri(veri, saat):
    yazi, renk = DURUMLAR[veri["discord_status"]]
    for etkinlik in veri["activities"]:
        if etkinlik["name"].startswith(PROGRAMLAR):
            yazi += f", {etkinlik['name']} açık"
            break
    kisi = veri["discord_user"]
    return (
        f'<circle cx="70" cy="360" r="23" fill="#2D2340"/>{profil_resmi(kisi)}'
        f'<circle class="halka" cx="87" cy="376" r="6" fill="{renk}"/>'
        f'<circle cx="87" cy="376" r="7.5" fill="{renk}" stroke="#0D0A14" stroke-width="3"/>'
        f'<text x="112" y="355" font-size="20" font-weight="600">{escape(kisi["username"])}</text>'
        f'<text class="q" x="112" y="378" font-size="17">{escape(yazi)}</text>'
        f'<text class="q" x="796" y="366" font-size="17" text-anchor="end">Discord{saat}</text>'
    )


def spotify_satiri(sarki):
    renk = "#1ED760" if sarki else "#5A4D70"
    hareket = ' class="cubuk"' if sarki else ""
    cubuklar = "".join(
        f'<rect{hareket} style="animation-delay:-{i * 0.35:.2f}s" x="{764 + i * 9}" y="{452 - boy}" '
        f'width="5" height="{boy}" rx="2" fill="{renk}"/>'
        for i, boy in enumerate((16, 26, 20, 12))
    )
    if not sarki:
        return (
            '<rect x="46" y="416" width="48" height="48" rx="6" fill="#2D2340"/>'
            f'<text class="q" x="112" y="446" font-size="18">Şu an müzik çalmıyor</text>{cubuklar}'
        )
    kapak, adres = "", (sarki.get("album_art_url") or "").replace("0000b273", "00001e02")  # küçük kapak
    if adres.startswith("https://i.scdn.co/"):
        kapak = (
            '<image x="46" y="416" width="48" height="48" clip-path="url(#al)" '
            f'xlink:href="data:image/jpeg;base64,{resim(adres)}"/>'
        )
    return (
        f'<rect x="46" y="416" width="48" height="48" rx="6" fill="#2D2340"/>{kapak}'
        f'<text x="112" y="435" font-size="20" font-weight="600">{kisalt(sarki["song"], 48)}</text>'
        f'<text class="q" x="112" y="459" font-size="17">{kisalt(sarki["artist"], 60)}</text>{cubuklar}'
    )


def kart_uret(saat=""):
    veri = json.loads(indir(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}"))["data"]
    kart = (KLASOR / "template.svg").read_text(encoding="utf-8")
    kart = kart.replace("{{DUMAN}}", duman())
    kart = kart.replace("{{DISCORD}}", discord_satiri(veri, saat))
    return kart.replace("{{SPOTIFY}}", spotify_satiri(veri.get("spotify")))


if __name__ == "__main__":
    simdi = datetime.now(timezone(timedelta(hours=3)))
    (KLASOR / "rescore.svg").write_text(kart_uret(f", {simdi:%H:%M}"), encoding="utf-8")
