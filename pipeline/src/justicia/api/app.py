"""API pública de Justicia Transparente (FastAPI).

Correr en desarrollo:
    API_DATABASE_URL=postgresql://api:clave@localhost/justicia \\
        uvicorn justicia.api.app:app --reload
Documentación interactiva: http://localhost:8000/docs

Decisión de diseño: la API NO entrega el PDF original. Los PDF del tribunal
tienen datos personales sin testar (ver docs/03b). Solo se publica el texto
enmascarado.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

import asyncpg
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from .. import __version__
from ..core.db import _configurar
from . import consultas
from .modelos import Estadisticas, Fuente, Pagina, Salud, Sentencia, SentenciaResumen

LIMITE_MAXIMO = 100


def create_app(dsn: str | None = None, pool: asyncpg.Pool | None = None) -> FastAPI:
    """Crea la aplicación.

    - `dsn`: la app abre y cierra su propio pool (uso normal).
    - `pool`: se usa un pool ya abierto (pruebas).
    """

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI):
        if pool is not None:
            app.state.pool = pool
            yield
            return
        app.state.pool = await asyncpg.create_pool(
            dsn or os.environ.get("API_DATABASE_URL", "postgresql:///justicia"),
            min_size=1, max_size=10, init=_configurar,
            server_settings={"search_path": "justicia,public",
                             "default_transaction_read_only": "on"})
        yield
        await app.state.pool.close()

    app = FastAPI(
        title="Justicia Transparente",
        version=__version__,
        description=(
            "Consulta y búsqueda de sentencias de los Poderes Judiciales estatales de "
            "México. Los textos tienen los datos personales enmascarados."),
        lifespan=ciclo_de_vida,
    )
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

    if pool is not None:
        app.state.pool = pool   # disponible aunque el cliente no ejecute el lifespan

    def _pool(request: Request) -> asyncpg.Pool:
        return request.app.state.pool

    @app.get("/v1/salud", response_model=Salud, tags=["sistema"])
    async def salud(request: Request):
        try:
            await _pool(request).fetchval("SELECT 1")
            return Salud(estado="ok", base_de_datos=True)
        except (OSError, asyncpg.PostgresError):
            raise HTTPException(503, "sin conexión a la base de datos") from None

    @app.get("/v1/fuentes", response_model=list[Fuente], tags=["catálogo"])
    async def listar_fuentes(request: Request):
        return [Fuente(**dict(f)) for f in await consultas.fuentes(_pool(request))]

    @app.get("/v1/sentencias", response_model=Pagina, tags=["sentencias"])
    async def buscar_sentencias(
        request: Request,
        q: Annotated[str | None, Query(
            max_length=200, description='Búsqueda en el texto. Admite "frases" y -exclusiones.',
            examples=["feminicidio perspectiva de género"])] = None,
        fuente: Annotated[str | None, Query(examples=["nl-penal"])] = None,
        delito: Annotated[str | None, Query(max_length=100, examples=["robo"])] = None,
        sentido: Annotated[str | None, Query(examples=["CONDENATORIO"])] = None,
        juez: Annotated[str | None, Query(max_length=100)] = None,
        desde: Annotated[date | None, Query(description="Fecha de emisión mínima")] = None,
        hasta: Annotated[date | None, Query(description="Fecha de emisión máxima")] = None,
        limite: Annotated[int, Query(ge=1, le=LIMITE_MAXIMO)] = 20,
        desplazamiento: Annotated[int, Query(ge=0, le=10_000)] = 0,
    ):
        if desde and hasta and desde > hasta:
            raise HTTPException(422, "`desde` es posterior a `hasta`")
        filtros = consultas.Filtros(q=q, fuente=fuente, delito=delito, sentido=sentido,
                                    juez=juez, desde=desde, hasta=hasta)
        total, filas = await consultas.buscar(_pool(request), filtros, limite, desplazamiento)
        return Pagina(total=total, limite=limite, desplazamiento=desplazamiento,
                      resultados=[SentenciaResumen(**dict(f)) for f in filas])

    @app.get("/v1/sentencias/{sentencia_id}", response_model=Sentencia, tags=["sentencias"])
    async def obtener_sentencia(request: Request, sentencia_id: int):
        fila = await consultas.sentencia(_pool(request), sentencia_id)
        if fila is None:
            raise HTTPException(404, "sentencia no encontrada")
        datos = dict(fila)
        datos["enmascarado"] = datos["enmascarado"] or {}
        return Sentencia(**datos)

    @app.get("/v1/estadisticas", response_model=Estadisticas, tags=["catálogo"])
    async def ver_estadisticas(request: Request, fuente: str | None = None):
        return Estadisticas(**await consultas.estadisticas(_pool(request), fuente))

    return app


app = create_app()
