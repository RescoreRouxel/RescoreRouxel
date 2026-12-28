"""Son commitleri GitHub'dan çekip template.svg içine yazar."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

KULLANICI = "RescoreRouxel"
AYLAR = "Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara".split()


def api(yol):
    istek = urllib.request.Request("https://api.github.com" + yol)
    if token := os.environ.get("GITHUB_TOKEN"):
        istek.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(istek, timeout=20) as cevap:
        return json.load(cevap)


def son_commitler():
    liste = []
    for repo in api(f"/users/{KULLANICI}/repos?sort=pushed&per_page=10"):
        if repo["fork"] or repo["name"] == KULLANICI:
            continue
        try:
            commitler = api(f"/repos/{repo['full_name']}/commits?author={KULLANICI}&per_page=3")
        except urllib.error.HTTPError as hata:
            if hata.code == 409:  # repo henüz boş
                continue
            raise
        for c in commitler:
            liste.append((c["commit"]["author"]["date"], repo["name"], c["commit"]["message"].split("\n")[0]))
    return sorted(liste, reverse=True)[:3]


def kisalt(metin, sinir):
    return escape(metin if len(metin) <= sinir else metin[: sinir - 1].rstrip() + "…")


def satirlar(commitler):
    if not commitler:
        return '<text x="44" y="326" font-size="20">Henüz herkese açık proje yok</text>'
    parcalar = []
    for i, (tarih, repo, mesaj) in enumerate(commitler):
        y = 324 + i * 40
        gun = datetime.fromisoformat(tarih.replace("Z", "+00:00")).astimezone(timezone(timedelta(hours=3)))
        parcalar.append(
            f'<text x="44" y="{y}" font-size="20" font-weight="600">{kisalt(repo, 16)}</text>'
            f'<text x="226" y="{y}" font-size="20">{kisalt(mesaj, 46)}</text>'
            f'<text class="q" x="796" y="{y}" font-size="18" text-anchor="end">{gun.day} {AYLAR[gun.month - 1]}</text>'
        )
    return "\n".join(parcalar)


if __name__ == "__main__":
    with open("template.svg", encoding="utf-8") as f:
        kart = f.read().replace("<!--SATIRLAR-->", satirlar(son_commitler()))
    with open("rescore.svg", "w", encoding="utf-8") as f:
        f.write(kart)
