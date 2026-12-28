"""Discord durumunu çekip template.svg içine yazar."""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

KULLANICI = "RescoreRouxel"
DISCORD_ID = "382598495598542851"
DURUMLAR = {
    "online": ("Çevrimiçi", "#57C785"),
    "idle": ("Boşta", "#E8B04B"),
    "dnd": ("Meşgul", "#E5605B"),
    "offline": ("Çevrimdışı", "#7C7671"),
}
# Sadece bunlar gösterilir, oyunlar ve özel durum yazısı karta girmez.
PROGRAMLAR = ("Unity", "Visual Studio", "Cursor", "PyCharm", "Blender", "Godot")


def getir(adres):
    istek = urllib.request.Request(adres, headers={"User-Agent": KULLANICI})
    with urllib.request.urlopen(istek, timeout=20) as cevap:
        return json.load(cevap)


def discord_satiri(veri, saat):
    yazi, renk = DURUMLAR[veri["discord_status"]]
    for etkinlik in veri["activities"]:
        if etkinlik["name"].startswith(PROGRAMLAR):
            yazi += f", {etkinlik['name']} açık"
            break
    return (
        f'<circle cx="789" cy="116" r="6" fill="{renk}"/>'
        f'<text x="772" y="123" font-size="20" text-anchor="end">{escape(yazi)}</text>'
        f'<text style="fill:#E2D8F0" x="796" y="170" font-size="17" text-anchor="end">'
        f'Discord: {escape(veri["discord_user"]["username"])}, {saat}</text>'
    )


def main():
    simdi = datetime.now(timezone(timedelta(hours=3)))
    discord = getir(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}")["data"]
    with open("template.svg", encoding="utf-8") as f:
        kart = f.read()
    kart = kart.replace("{{DISCORD}}", discord_satiri(discord, f"{simdi:%H:%M}"))
    with open("rescore.svg", "w", encoding="utf-8") as f:
        f.write(kart)


if __name__ == "__main__":
    main()
