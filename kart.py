"""Discord durumunu çekip template.svg içine yazar."""
import base64
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

from duman import duman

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


def profil_resmi(kisi):
    if not kisi["avatar"]:
        return ""
    png = indir(f"https://cdn.discordapp.com/avatars/{DISCORD_ID}/{kisi['avatar']}.png?size=128")
    veri = base64.b64encode(png).decode()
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
        f'<text class="q" x="796" y="366" font-size="17" text-anchor="end">Discord, {saat}</text>'
    )


def main():
    simdi = datetime.now(timezone(timedelta(hours=3)))
    veri = json.loads(indir(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}"))["data"]
    with open("template.svg", encoding="utf-8") as f:
        kart = f.read()
    kart = kart.replace("{{DUMAN}}", duman())
    kart = kart.replace("{{DISCORD}}", discord_satiri(veri, f"{simdi:%H:%M}"))
    with open("rescore.svg", "w", encoding="utf-8") as f:
        f.write(kart)


if __name__ == "__main__":
    main()
