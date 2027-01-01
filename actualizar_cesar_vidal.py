#!/usr/bin/env python3
"""Genera cesar_vidal_secciones.xml: el feed de iVoox de La Voz de César Vidal
solo con Despegamos, Editorial y Así fue España (el mismo filtro que el script
de descarga). Lo ejecuta GitHub Actions."""
import html
import re
import sys
import unicodedata

import requests

FEED = "https://feeds.ivoox.com/feed_fg_f1102806_filtro_1.xml"
SALIDA = "cesar_vidal_secciones.xml"
PROPIO = "https://luisdrico-prog.github.io/ser-historia-feed/" + SALIDA
NOMBRE = "La Voz de César Vidal · Despegamos, Editorial y Así fue España"
MINIMO = 1000  # si salen menos, algo ha ido mal y no se toca el feed


def normalizar(texto):
    texto = unicodedata.normalize("NFD", html.unescape(texto or ""))
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").lower()


def interesa(item):
    m = re.search(r"<title>(.*?)</title>", item, re.S)
    t = (m.group(1).strip() if m else "")
    if t.startswith("<![CDATA["):
        t = t[9:-3]
    t = normalizar(t)
    return ("despegamos" in t or "asi fue espana" in t
            or re.search(r"\b(el\s+)?editorial\b", t) is not None)


def main():
    r = requests.get(FEED, headers={"User-Agent": "Mozilla/5.0 (feed-cesar-vidal)"}, timeout=180)
    r.raise_for_status()
    xml = r.content.decode("utf-8", errors="replace")
    ini, fin = xml.find("<item"), xml.rfind("</item>")
    if ini < 0 or fin < 0:
        sys.exit("El feed de iVoox no trae episodios; no toco nada.")
    fin += len("</item>")
    cab, pie = xml[:ini], xml[fin:]
    items = [it for it in re.findall(r"<item\b.*?</item>", xml[ini:fin], re.S) if interesa(it)]
    if len(items) < MINIMO:
        sys.exit(f"Solo {len(items)} episodios; no toco nada.")
    titulo = html.escape(NOMBRE, quote=False)
    cab = re.sub(r"<title>.*?</title>", f"<title>{titulo}</title>", cab, count=1, flags=re.S)
    cab = re.sub(r"(<image>.*?<title>).*?(</title>)", rf"\g<1>{titulo}\g<2>", cab, count=1, flags=re.S)
    cab = re.sub(r"\s*<atom:link[^>]*/>", "", cab)
    cab = re.sub(r"\s*<itunes:new-feed-url>.*?</itunes:new-feed-url>", "", cab, flags=re.S)
    if "xmlns:atom=" not in cab:
        cab = cab.replace("<rss ", '<rss xmlns:atom="http://www.w3.org/2005/Atom" ', 1)
    cab = cab.replace("<channel>", f'<channel>\n    <atom:link href="{PROPIO}" rel="self" type="application/rss+xml"/>', 1)
    open(SALIDA, "w", encoding="utf-8").write(cab + "\n".join(items) + pie)
    print(f"César Vidal: {len(items)} episodios")


if __name__ == "__main__":
    main()
