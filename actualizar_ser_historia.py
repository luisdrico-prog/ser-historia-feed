#!/usr/bin/env python3
"""Añade a ser_historia_completo.xml los programas nuevos de SER Historia que
aparecen en nachoares.com. Lo ejecuta GitHub Actions; no toca los que ya están."""
import re
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

import requests
from bs4 import BeautifulSoup

FEED = "ser_historia_completo.xml"
LISTADO = "https://nachoares.com/ser_historia/"
CABECERA = {"User-Agent": "Mozilla/5.0 (feed-ser-historia)"}
RE_TITULO = re.compile(r"^SER Historia\s+(\d{1,4})(?!\d)\s*(.*?)\s*(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})\s*$", re.I)


def pagina(url):
    r = requests.get(url, headers=CABECERA, timeout=60)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def fichas_nuevas(ultimo):
    nuevas = {}
    for n in range(1, 6):  # como mucho 5 páginas del listado (150 programas)
        url = LISTADO if n == 1 else f"{LISTADO}page/{n}/"
        try:
            doc = pagina(url)
        except requests.RequestException:
            break
        hay_nuevas = False
        for art in doc.find_all("article"):
            a = art.find("a", href=re.compile(r"/ser_historia/"))
            titulo = art.find(["h2", "h3"])
            if not a or not titulo:
                continue
            texto = " ".join(titulo.get_text(" ").split())
            m = RE_TITULO.match(texto)
            if not m:
                continue
            numero = int(m.group(1))
            if numero <= ultimo:
                continue
            hay_nuevas = True
            anio = int(m.group(5)) + (2000 if int(m.group(5)) < 100 else 0)
            meta = art.find(class_="post-meta") or art.find("p")
            nuevas[numero] = {
                "n": numero, "tema": m.group(2).strip(" ·-"), "link": a["href"],
                "fecha": datetime(anio, int(m.group(4)), int(m.group(3)), 18, tzinfo=timezone.utc),
                "temporada": (meta.get_text().split(",")[0].strip() if meta else ""),
            }
        if not hay_nuevas:
            break
    return [nuevas[k] for k in sorted(nuevas)]


def completar(f):
    doc = pagina(f["link"])
    iframe = doc.find("iframe", src=re.compile(r"ivoox"))
    m = iframe and re.search(r"_(\d+)_", iframe["src"])
    if not m:
        return False
    f["id"] = m.group(1)
    seccion = iframe.find_parent(class_=re.compile(r"et_pb_row|et_pb_section"))
    parrafos = [p.get_text(" ", strip=True) for p in (seccion.find_all("p") if seccion else [])]
    f["desc"] = "\n\n".join(p for p in parrafos if len(p) > 30) or f["tema"]
    og = doc.find("meta", property="og:image")
    f["img"] = og["content"] if og and og.get("content") else ""
    return True


def item(f):
    desc = f["desc"] + (f"\n\n{f['temporada']}" if f["temporada"] else "")
    imagen = f'\n      <itunes:image href="{escape(f["img"])}"/>' if f["img"] else ""
    return (f"""    <item>
      <title>{escape(f"SER Historia {f['n']} · {f['tema']}")}</title>
      <link>{escape(f['link'])}</link>
      <guid isPermaLink="false">ser-historia-{f['n']}-ivoox-{f['id']}</guid>
      <pubDate>{format_datetime(f['fecha']).replace('GMT', '+0000')}</pubDate>
      <description>{escape(desc)}</description>
      <enclosure url="https://www.ivoox.com/ser-historia_mf_{f['id']}_feed_1.mp3" type="audio/mpeg" length="0"/>
      <itunes:episode>{f['n']}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>{imagen}
    </item>
""")


def main():
    xml = open(FEED, encoding="utf-8").read()
    numeros = [int(x) for x in re.findall(r"<itunes:episode>(\d+)</itunes:episode>", xml)]
    ultimo = max(numeros)
    nuevas = [f for f in fichas_nuevas(ultimo) if completar(f)]
    if not nuevas:
        print(f"SER Historia: nada nuevo (último, {ultimo})")
        return
    bloque = "".join(item(f) for f in sorted(nuevas, key=lambda f: -f["n"]))
    i = xml.index("    <item>")
    xml = xml[:i] + bloque + xml[i:]
    ahora = format_datetime(datetime.now(timezone.utc)).replace("GMT", "+0000")
    xml = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", f"<lastBuildDate>{ahora}</lastBuildDate>", xml, count=1)
    open(FEED, "w", encoding="utf-8").write(xml)
    print("SER Historia: añadidos " + ", ".join(str(f["n"]) for f in nuevas))


if __name__ == "__main__":
    sys.exit(main())
