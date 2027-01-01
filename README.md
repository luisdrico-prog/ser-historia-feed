# SER Historia · Archivo completo

Feed RSS personal (no oficial) con los programas completos de **SER Historia** (Cadena SER, Nacho Ares), desde el nº 1 (2009).

- Índice sacado de las fichas de programa de [nachoares.com](https://nachoares.com/ser_historia/).
- Los audios no están aquí: cada episodio apunta a su audio en iVoox.

URL para suscribirse en una app de podcasts o RSS:

https://luisdrico-prog.github.io/ser-historia-feed/ser_historia_completo.xml

(También funciona la copia en bruto: https://raw.githubusercontent.com/luisdrico-prog/ser-historia-feed/main/ser_historia_completo.xml)

## La Voz de César Vidal · Despegamos, Editorial y Así fue España

Solo esas tres secciones del feed de iVoox de La Voz de César Vidal:

https://luisdrico-prog.github.io/ser-historia-feed/cesar_vidal_secciones.xml

Se actualiza solo cada 6 horas (ver abajo).

## Actualización automática

GitHub Actions (`.github/workflows/actualizar.yml`) se ejecuta cada 6 horas:

- `actualizar_ser_historia.py` añade los programas nuevos de SER Historia que aparecen en nachoares.com.
- `actualizar_cesar_vidal.py` vuelve a generar el feed de César Vidal con Despegamos, Editorial y Así fue España.

Se puede lanzar a mano desde la pestaña Actions → «Actualizar feeds» → «Run workflow».

## Juan Antonio Cebrián · Pasajes de la Historia y Pasajes del Terror

https://luisdrico-prog.github.io/ser-historia-feed/cebrian_pasajes.xml

Sacado del canal de iVoox «JUAN ANTONIO CEBRIÁN». Los Pasajes del Terror incluyen los casos de «Psicokillers».
