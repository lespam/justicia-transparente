"""Reconocimiento de los portales de los 32 Poderes Judiciales.

Antes de escribir un adaptador hay que saber si el portal publica sentencias
y cómo. Este módulo hace pocas solicitudes por estado (robots.txt, la página
principal y, como máximo, las 3 páginas candidatas más prometedoras) a través
del gateway de cortesía, y busca enlaces a sentencias o versiones públicas.

Uso:
    python -m justicia.reconocimiento ../web_poder_judicial_por_estado.csv salida.json
"""

from __future__ import annotations

import asyncio
import csv
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from .config import USER_AGENT
from .core.http import BloqueadoPorRobots, ClienteCortes, ErrorCosecha, RobotsInalcanzable

# Palabras que indican una sección de sentencias públicas (sin acentos, minúsculas).
CLAVES = {
    "sentencia": 3, "versiones publicas": 3, "version publica": 3,
    "resoluciones": 2, "resolucion": 1, "boletin judicial": 1, "listas de acuerdos": 1,
    "transparencia": 1, "jurisprudencia": 1, "tesis": 1,
}
EXTENSIONES_DOC = (".pdf", ".doc", ".docx")


def _plano(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return " ".join("".join(c for c in texto if unicodedata.category(c) != "Mn").split())


@dataclass
class Enlace:
    texto: str
    url: str
    puntos: int


@dataclass
class Reporte:
    clave_agee: int
    entidad: str
    portal: str
    accesible: bool = False
    estado_http: int | None = None
    url_final: str | None = None
    bloqueado_robots: bool = False
    tecnologia: list[str] = field(default_factory=list)
    candidatos: list[Enlace] = field(default_factory=list)
    revisados: list[dict] = field(default_factory=list)
    error: str | None = None


def tecnologia(html: str) -> list[str]:
    señales = {
        "asp.net webforms": "__VIEWSTATE" in html,
        "wordpress": "wp-content" in html,
        "joomla": "/media/jui/" in html or "joomla" in html.lower(),
        "drupal": "drupal" in html.lower(),
        "spa javascript": bool(re.search(r'<div id="(root|app)"></div>', html)),
        "captcha": "recaptcha" in html.lower() or "captcha" in html.lower(),
    }
    return [nombre for nombre, presente in señales.items() if presente]


def enlaces_candidatos(html: str, base: str) -> list[Enlace]:
    soup = BeautifulSoup(html, "html.parser")
    vistos: dict[str, Enlace] = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        texto = " ".join(a.get_text(" ", strip=True).split())[:120]
        url = urljoin(base, href)
        donde = _plano(f"{texto} {href}")
        puntos = sum(p for clave, p in CLAVES.items() if clave in donde)
        if puntos and (url not in vistos or vistos[url].puntos < puntos):
            vistos[url] = Enlace(texto, url, puntos)
    return sorted(vistos.values(), key=lambda e: -e.puntos)


def resumen_pagina(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    docs = [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)
            if urlsplit(a["href"]).path.lower().endswith(EXTENSIONES_DOC)]
    titulo = soup.title.get_text(strip=True)[:100] if soup.title else ""
    plano = _plano(soup.get_text(" ", strip=True))
    return {
        "url": url, "titulo": titulo, "documentos": len(docs),
        "ejemplo_documento": docs[0] if docs else None,
        "menciona_sentencias": "sentencia" in plano,
        "tiene_formulario": soup.find("form") is not None,
        "tecnologia": tecnologia(html),
    }


async def reconocer(clave: int, entidad: str, portal: str, **cliente_kw) -> Reporte:
    reporte = Reporte(clave, entidad, portal)
    async with ClienteCortes(USER_AGENT, max_intentos=2, timeout=40, **cliente_kw) as c:
        try:
            r = await c.get(portal)
        except RobotsInalcanzable:
            reporte.error = "inalcanzable desde esta red"
            return reporte
        except BloqueadoPorRobots:
            reporte.bloqueado_robots = True
            return reporte
        except (ErrorCosecha, httpx.HTTPError) as e:
            reporte.error = f"{type(e).__name__}: {e}"[:300]
            return reporte
        reporte.accesible, reporte.estado_http = True, r.status_code
        reporte.url_final = str(r.url)
        reporte.tecnologia = tecnologia(r.text)
        reporte.candidatos = enlaces_candidatos(r.text, str(r.url))[:15]

        # Visita las 3 candidatas con más puntos, solo dentro de páginas HTML.
        for enlace in [e for e in reporte.candidatos
                       if not urlsplit(e.url).path.lower().endswith(EXTENSIONES_DOC)][:3]:
            try:
                p = await c.get(enlace.url)
                if "html" in p.headers.get("content-type", ""):
                    reporte.revisados.append(resumen_pagina(p.text, str(p.url)))
            except BloqueadoPorRobots:
                reporte.revisados.append({"url": enlace.url, "bloqueado_robots": True})
            except (ErrorCosecha, httpx.HTTPError) as e:
                reporte.revisados.append({"url": enlace.url, "error": f"{type(e).__name__}"})
    return reporte


async def reconocer_todos(ruta_csv: str, concurrencia: int = 8) -> list[Reporte]:
    with open(ruta_csv, encoding="utf-8-sig", newline="") as f:
        estados = [(int(x["Clave de AGEE"]), x["Nombre de AGEE"], x["Website del Poder Judicial"])
                   for x in csv.DictReader(f)]
    # Cada estado es un host distinto: se pueden revisar en paralelo sin
    # romper el límite por host del gateway.
    limite = asyncio.Semaphore(concurrencia)

    async def uno(e):
        async with limite:
            return await reconocer(*e)

    return await asyncio.gather(*(uno(e) for e in estados))


def main() -> None:
    entrada, salida = sys.argv[1], sys.argv[2]
    reportes = asyncio.run(reconocer_todos(entrada))
    with open(salida, "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in reportes], f, ensure_ascii=False, indent=2)
    print(f"{len(reportes)} portales revisados → {salida}")


if __name__ == "__main__":
    main()
