"""API contra PostgreSQL real, conectada con el rol de solo lectura."""

from datetime import date

import asyncpg
import httpx
import pytest

from justicia.api.app import create_app
from justicia.core.db import _configurar

SENTENCIAS = [
    # (texto_sha, fecha, sentido, delitos, procedimiento, juez, texto)
    (b"\x01" * 32, "2026-11-06", "CONDENATORIO", ["FEMINICIDIO CALIFICADO"], "juicio oral",
     "ANA LAURA TREVIÑO GARZA",
     "Comete el delito de feminicidio quien prive de la vida a una mujer por razones de "
     "género. Se juzga con perspectiva de género. [PERSONA] declaró. " * 20),
    (b"\x02" * 32, "2026-11-05", "ABSOLUTORIO", ["ROBO CON VIOLENCIA"], "juicio oral",
     "DANIEL CORTÉS AGUIRRE", "Se absuelve por el delito de robo con violencia. " * 30),
    (b"\x03" * 32, "2026-10-01", "CONDENATORIO", ["ROBO CALIFICADO", "LESIONES"], "abreviado",
     "DANIEL CORTÉS AGUIRRE", "Procedimiento abreviado por robo calificado y lesiones. " * 30),
]


@pytest.fixture
async def cliente(dsn):
    admin = await asyncpg.connect(dsn)
    await admin.execute(
        "INSERT INTO justicia.archivo VALUES ($1, 10, 'application/pdf', 'raw/x.pdf')", b"\x00" * 32)
    for sha, fecha, sentido, delitos, proc, juez, texto in SENTENCIAS:
        sid = await admin.fetchval(
            """INSERT INTO justicia.sentencia (fuente_id, archivo_sha256, texto_sha256, materia,
                   juez, sentido_fallo, delitos, fecha_emision, texto_publico,
                   metadatos_extra, num_paginas, extractor_version, metadatos_version)
               VALUES ('nl-penal', $1, $2, 'penal', $3, $4, $5, $6, $7, $8::jsonb,
                       10, 'x', 'y') RETURNING id""",
            b"\x00" * 32, sha, juez, sentido, delitos, date.fromisoformat(fecha), texto,
            f'{{"procedimiento": "{proc}", "enmascarado": {{"conteos": {{"PERSONA": 3}}}}}}')
        await admin.execute(
            "INSERT INTO privado.texto_original VALUES ($1, 'TEXTO SECRETO')", sid)
    await admin.close()

    # Mismo rol que la API en producción: justicia_lectura, sin acceso a `privado`.
    pool = await asyncpg.create_pool(
        dsn, min_size=1, max_size=2, init=_configurar,
        server_settings={"search_path": "justicia,public", "role": "justicia_lectura"})
    app = create_app(pool=pool)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="http://prueba") as c:
        c.pool = pool
        yield c
    await pool.close()


async def test_salud_y_fuentes(cliente):
    assert (await cliente.get("/v1/salud")).json() == {"estado": "ok", "base_de_datos": True}
    fuentes = (await cliente.get("/v1/fuentes")).json()
    assert fuentes[0]["id"] == "nl-penal" and fuentes[0]["sentencias"] == 3


async def test_busqueda_sin_acentos_con_fragmento(cliente):
    r = (await cliente.get("/v1/sentencias", params={"q": "perspectiva de genero"})).json()
    assert r["total"] == 1
    primero = r["resultados"][0]
    assert primero["delitos"] == ["FEMINICIDIO CALIFICADO"]
    assert "<b>" in primero["fragmento"] and primero["relevancia"] > 0


async def test_filtros(cliente):
    async def total(**params):
        return (await cliente.get("/v1/sentencias", params=params)).json()["total"]

    assert await total() == 3
    assert await total(delito="robo") == 2
    assert await total(delito="lesiones", sentido="condenatorio") == 1
    assert await total(juez="cortes") == 2                 # sin acento
    assert await total(desde="2026-11-01") == 2
    assert await total(q="robo", sentido="ABSOLUTORIO") == 1


async def test_orden_y_paginacion(cliente):
    r = (await cliente.get("/v1/sentencias", params={"limite": 2})).json()
    assert [s["fecha_emision"] for s in r["resultados"]] == ["2026-11-06", "2026-11-05"]
    r2 = (await cliente.get("/v1/sentencias", params={"limite": 2, "desplazamiento": 2})).json()
    assert [s["fecha_emision"] for s in r2["resultados"]] == ["2026-10-01"]


async def test_detalle_solo_texto_enmascarado(cliente):
    lista = (await cliente.get("/v1/sentencias", params={"limite": 1})).json()
    detalle = (await cliente.get(f"/v1/sentencias/{lista['resultados'][0]['id']}")).json()
    assert "[PERSONA]" in detalle["texto"]
    assert "TEXTO SECRETO" not in str(detalle)
    assert detalle["enmascarado"] == {"PERSONA": 3}


async def test_errores(cliente):
    assert (await cliente.get("/v1/sentencias/999999")).status_code == 404
    assert (await cliente.get("/v1/sentencias", params={"limite": 500})).status_code == 422
    r = await cliente.get("/v1/sentencias", params={"desde": "2026-12-01", "hasta": "2026-01-01"})
    assert r.status_code == 422


async def test_estadisticas(cliente):
    e = (await cliente.get("/v1/estadisticas")).json()
    assert e["sentencias"] == 3 and e["paginas"] == 30
    assert {"valor": "CONDENATORIO", "total": 2} in e["por_sentido"]
    assert {"valor": "abreviado", "total": 1} in e["por_procedimiento"]


async def test_el_rol_de_la_api_no_lee_lo_privado(cliente):
    # Defensa en profundidad: aunque una consulta de la API pidiera el texto
    # original, PostgreSQL la rechazaría.
    with pytest.raises(asyncpg.InsufficientPrivilegeError):
        await cliente.pool.fetch("SELECT * FROM privado.texto_original")
    with pytest.raises(asyncpg.InsufficientPrivilegeError):
        await cliente.pool.fetch("SELECT * FROM justicia.solicitud_http")
