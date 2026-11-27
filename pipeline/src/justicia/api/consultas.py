"""SQL de la API. Solo lectura, solo esquema `justicia`.

La API se conecta con un usuario del rol `justicia_lectura` (migración 001),
que no puede leer `privado.texto_original` ni `solicitud_http`. Aunque hubiera
un error en este archivo, la base de datos no entregaría el texto original.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any

import asyncpg

CONFIG = "justicia.es_unaccent"

_COLUMNAS_RESUMEN = """
    s.id, s.fuente_id AS fuente, s.fecha_emision, s.fecha_publicacion, s.juez,
    s.sentido_fallo, s.delitos, s.metadatos_extra->>'procedimiento' AS procedimiento,
    s.metadatos_extra->>'municipio' AS municipio, s.num_paginas
"""


@dataclass
class Filtros:
    q: str | None = None
    fuente: str | None = None
    delito: str | None = None
    sentido: str | None = None
    juez: str | None = None
    desde: date | None = None
    hasta: date | None = None

    # Construidos por where()
    condiciones: list[str] = field(default_factory=list, init=False)
    valores: list[Any] = field(default_factory=list, init=False)

    def _param(self, valor: Any) -> str:
        self.valores.append(valor)
        return f"${len(self.valores)}"

    def where(self) -> str:
        self.condiciones, self.valores = [], []
        if self.q:
            self.condiciones.append(
                f"s.busqueda @@ websearch_to_tsquery('{CONFIG}', {self._param(self.q)})")
        if self.fuente:
            self.condiciones.append(f"s.fuente_id = {self._param(self.fuente)}")
        if self.delito:
            # Coincidencia parcial y sin acentos dentro del arreglo de delitos.
            p = self._param(f"%{self.delito}%")
            self.condiciones.append(
                f"EXISTS (SELECT 1 FROM unnest(s.delitos) d "
                f"WHERE public.unaccent(d) ILIKE public.unaccent({p}))")
        if self.sentido:
            self.condiciones.append(f"s.sentido_fallo = upper({self._param(self.sentido)})")
        if self.juez:
            self.condiciones.append(
                f"public.unaccent(s.juez) ILIKE public.unaccent({self._param('%' + self.juez + '%')})")
        if self.desde:
            self.condiciones.append(f"s.fecha_emision >= {self._param(self.desde)}")
        if self.hasta:
            self.condiciones.append(f"s.fecha_emision <= {self._param(self.hasta)}")
        return ("WHERE " + " AND ".join(self.condiciones)) if self.condiciones else ""


async def buscar(pool: asyncpg.Pool, f: Filtros, limite: int, desplazamiento: int
                 ) -> tuple[int, list[asyncpg.Record]]:
    where = f.where()
    total = await pool.fetchval(f"SELECT count(*) FROM sentencia s {where}", *f.valores)

    if f.q:
        q = f"websearch_to_tsquery('{CONFIG}', $1)"   # q siempre es $1 cuando existe
        extra = (f", ts_rank(s.busqueda, {q}) AS relevancia, "
                 f"ts_headline('{CONFIG}', s.texto_publico, {q}, "
                 f"'MaxFragments=1, MaxWords=30, MinWords=12') AS fragmento")
        orden = "relevancia DESC, s.fecha_emision DESC NULLS LAST, s.id DESC"
    else:
        extra, orden = "", "s.fecha_emision DESC NULLS LAST, s.id DESC"

    n = len(f.valores)
    filas = await pool.fetch(
        f"SELECT {_COLUMNAS_RESUMEN} {extra} FROM sentencia s {where} "
        f"ORDER BY {orden} LIMIT ${n + 1} OFFSET ${n + 2}",
        *f.valores, limite, desplazamiento)
    return total, filas


async def sentencia(pool: asyncpg.Pool, sentencia_id: int) -> asyncpg.Record | None:
    return await pool.fetchrow(
        f"""SELECT {_COLUMNAS_RESUMEN}, s.expediente, s.descripcion,
                   s.metadatos_extra->>'tipo_resolucion' AS tipo_resolucion,
                   s.metadatos_extra->'enmascarado'->'conteos' AS enmascarado,
                   s.texto_publico AS texto
              FROM sentencia s WHERE s.id = $1""",
        sentencia_id)


async def fuentes(pool: asyncpg.Pool) -> list[asyncpg.Record]:
    return await pool.fetch(
        """SELECT f.id, f.entidad, f.materia, f.url_base,
                  count(s.id) AS sentencias, max(s.fecha_publicacion) AS ultima_publicacion
             FROM fuente f LEFT JOIN sentencia s ON s.fuente_id = f.id
            WHERE f.activa
            GROUP BY f.id ORDER BY f.id""")


async def estadisticas(pool: asyncpg.Pool, fuente: str | None) -> dict[str, Any]:
    filtro, args = ("WHERE fuente_id = $1", [fuente]) if fuente else ("", [])
    async with pool.acquire() as c:
        totales = await c.fetchrow(
            f"SELECT count(*) AS sentencias, coalesce(sum(num_paginas), 0) AS paginas "
            f"FROM sentencia {filtro}", *args)

        async def conteo(expresion: str, desde: str = "sentencia", limite: int = 20):
            filas = await c.fetch(
                f"SELECT {expresion} AS valor, count(*) AS total FROM {desde} {filtro} "
                f"GROUP BY 1 HAVING {expresion} IS NOT NULL ORDER BY 2 DESC, 1 LIMIT {limite}",
                *args)
            return [dict(f) for f in filas]

        return {
            **dict(totales),
            "por_sentido": await conteo("sentido_fallo"),
            "por_procedimiento": await conteo("metadatos_extra->>'procedimiento'"),
            "delitos_frecuentes": await conteo(
                "d", "sentencia CROSS JOIN LATERAL unnest(delitos) AS d", 10),
        }
