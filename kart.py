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
        '<rect y="212" width="840" height="50" fill="#fff" opacity=".055"/>'
        f'<circle cx="51" cy="237" r="6" fill="{renk}"/>'
        f'<text x="70" y="244" font-size="20">{escape(yazi)}</text>'
        f'<text class="q" x="796" y="243" font-size="17" text-anchor="end">'
        f'Discord: {escape(veri["discord_user"]["username"])}, saat {saat}</text>'
    )


def proje_satirlari(projeler):
    parcalar, y = [], 340
    for p in projeler:
        parcalar.append(f'<text x="420" y="{y}" font-size="20" font-weight="600">{escape(p["name"])}</text>')
        for satir in textwrap.wrap(p["description"], 44, max_lines=2, placeholder="…"):
            y += 24
            parcalar.append(f'<text class="q" x="420" y="{y}" font-size="17">{escape(satir)}</text>')
        y += 38
    return "\n".join(parcalar), y


def main():
    simdi = datetime.now(timezone(timedelta(hours=3)))
    discord = getir(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}")["data"]
    repolar = getir(f"https://api.github.com/users/{KULLANICI}/repos?sort=pushed&per_page=30")
    projeler = [r for r in repolar if r["description"] and not r["fork"] and r["name"] != KULLANICI][:3]
    projeler_svg, y = proje_satirlari(projeler)
    with open("template.svg", encoding="utf-8") as f:
        kart = f.read()
    kart = kart.replace("{{H}}", str(max(462, y)))
    kart = kart.replace("{{ICERIK}}", discord_satiri(discord, f"{simdi:%H:%M}") + "\n" + projeler_svg)
    with open("rescore.svg", "w", encoding="utf-8") as f:
        f.write(kart)


if __name__ == "__main__":
    main()
