"""Discord durumunu ve projeleri çekip template.svg içine yazar."""
import json
import os
import textwrap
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
    token = os.environ.get("GITHUB_TOKEN")
    if token and adres.startswith("https://api.github.com/"):
        istek.add_header("Authorization", f"Bearer {token}")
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


def proje_satirlari(projeler):
    parcalar = []
    for i, p in enumerate(projeler):
        y = 361 + i * 60
        aciklama = textwrap.shorten(p["description"], 62, placeholder="…")
        parcalar.append(
            f'<text x="44" y="{y}" font-size="20" font-weight="600">{escape(p["name"])}</text>'
            f'<text class="q" x="210" y="{y}" font-size="17">{escape(aciklama)}</text>'
            f'<text x="796" y="{y}" font-size="17" text-anchor="end">{escape(p["language"] or "")}</text>'
        )
        if i:
            parcalar.append(f'<path d="M44 {y - 36.5}H796" stroke="#2C2538"/>')
    return "\n".join(parcalar)


def main():
    simdi = datetime.now(timezone(timedelta(hours=3)))
    discord = getir(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}")["data"]
    repolar = getir(f"https://api.github.com/users/{KULLANICI}/repos?sort=pushed&per_page=30")
    projeler = [r for r in repolar if r["description"] and not r["fork"] and r["name"] != KULLANICI][:3]
    with open("template.svg", encoding="utf-8") as f:
        kart = f.read()
    yukseklik = 324 + 60 * len(projeler)
    kart = kart.replace("{{H}}", str(yukseklik)).replace("{{K}}", str(yukseklik - 1))
    kart = kart.replace("{{DISCORD}}", discord_satiri(discord, f"{simdi:%H:%M}"))
    kart = kart.replace("{{PROJELER}}", proje_satirlari(projeler))
    with open("rescore.svg", "w", encoding="utf-8") as f:
        f.write(kart)


if __name__ == "__main__":
    main()
