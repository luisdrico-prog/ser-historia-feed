#!/usr/bin/env python3
"""Genera documentos_rne.xml con TODO el archivo de Documentos RNE (el feed
oficial de RTVE solo trae los 20 últimos). Usa la API pública de RTVE, igual
que descargar_todos.py. Lo ejecuta GitHub Actions."""
import html
import time
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

import requests

PROGRAMA = 1938
API = f"https://api.rtve.es/api/programas/{PROGRAMA}/audios.json"
SALIDA = "documentos_rne.xml"
PROPIO = "https://luisdrico-prog.github.io/ser-historia-feed/" + SALIDA
MINIMO = 100
CABECERA = {"User-Agent": "Mozilla/5.0 (feed-documentos-rne)"}


def fecha(texto):
    for formato in ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime((texto or "").strip()[:19], formato).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def audios():
    pagina, total = 1, 1
    while pagina <= total:
        r = requests.get(API, params={"size": 100, "page": pagina}, headers=CABECERA, timeout=60)
        r.raise_for_status()
        datos = r.json().get("page", {})
        total = datos.get("totalPages", 1)
        yield from datos.get("items", [])
        pagina += 1
        time.sleep(0.3)


def item(it):
    enlace = ""
    for calidad in it.get("qualities") or []:
        if calidad.get("filePath"):
            enlace = calidad["filePath"]
            break
    if not enlace:
        return None
    enlace = enlace.replace("http://", "https://", 1)
    titulo = html.unescape(it.get("title") or "Sin título").strip()
    f = fecha(it.get("publicationDate") or it.get("dateOfEmission"))
    desc = html.unescape(it.get("description") or it.get("shortDescription") or titulo)
    pagina = it.get("htmlUrl") or "https://www.rtve.es/play/audios/documentos-rne/"
    duracion = it.get("duration")
    dur = f"\n      <itunes:duration>{int(duracion) // 1000}</itunes:duration>" if isinstance(duracion, (int, float)) and duracion > 0 else ""
    guid = it.get("id") or enlace
    return f"""    <item>
      <title>{escape(titulo)}</title>
      <link>{escape(pagina)}</link>
      <guid isPermaLink="false">rtve-{escape(str(guid))}</guid>{f"{chr(10)}      <pubDate>{format_datetime(f).replace('GMT', '+0000')}</pubDate>" if f else ""}
      <description>{escape(desc)}</description>
      <enclosure url="{escape(enlace)}" type="audio/mpeg" length="0"/>{dur}
    </item>
""", (f or datetime(1970, 1, 1, tzinfo=timezone.utc))


def main():
    todos = list(audios())
    elementos = [x for x in (item(it) for it in todos) if x]
    foto = next((it.get(k) for it in todos for k in ("imageSEO", "thumbnail", "image") if isinstance(it.get(k), str) and it.get(k).startswith("http")), "")
    imagen = f'    <itunes:image href="{escape(foto)}"/>\n' if foto else ""
    if len(elementos) < MINIMO:
        raise SystemExit(f"Solo {len(elementos)} audios; no toco nada.")
    elementos.sort(key=lambda x: x[1], reverse=True)
    ahora = format_datetime(datetime.now(timezone.utc)).replace("GMT", "+0000")
    cab = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <atom:link href="{PROPIO}" rel="self" type="application/rss+xml"/>
    <title>Documentos RNE · Archivo completo</title>
    <link>https://www.rtve.es/play/audios/documentos-rne/</link>
    <language>es</language>
    <description>Todos los documentales de Documentos RNE (Radio Nacional de España). Feed personal no oficial con el archivo completo; los audios se reproducen desde RTVE.</description>
    <itunes:author>RNE · Radio Nacional de España</itunes:author>
{imagen}    <itunes:category text="History"/>
    <itunes:explicit>false</itunes:explicit>
    <lastBuildDate>{ahora}</lastBuildDate>
"""
    open(SALIDA, "w", encoding="utf-8").write(cab + "".join(x[0] for x in elementos) + "  </channel>\n</rss>\n")
    print(f"Documentos RNE: {len(elementos)} audios")


if __name__ == "__main__":
    main()
