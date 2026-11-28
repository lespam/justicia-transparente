"""Fixtures compartidas: una base de datos nueva por prueba.

Requiere TEST_ADMIN_DSN, una conexión con permiso para crear bases de datos:
    TEST_ADMIN_DSN=postgresql://postgres@localhost/postgres pytest
Sin esa variable, las pruebas con base de datos se omiten.
"""

import os
import uuid
from pathlib import Path

import asyncpg
import pytest

from justicia.core.db import Repositorio

ADMIN = os.environ.get("TEST_ADMIN_DSN")
ESQUEMA = Path(__file__).parents[1] / "sql" / "001_esquema_inicial.sql"


@pytest.fixture
async def dsn():
    """DSN de una base nueva con la migración 001 aplicada."""
    if not ADMIN:
        pytest.skip("TEST_ADMIN_DSN no definido")
    nombre = f"jt_prueba_{uuid.uuid4().hex[:8]}"
    admin = await asyncpg.connect(ADMIN)
    await admin.execute(f"CREATE DATABASE {nombre}")
    url = ADMIN.rsplit("/", 1)[0] + f"/{nombre}"
    try:
        c = await asyncpg.connect(url)
        await c.execute(ESQUEMA.read_text())
        await c.close()
        yield url
    finally:
        await admin.execute(f"DROP DATABASE {nombre} WITH (FORCE)")
        await admin.close()


@pytest.fixture
async def repo(dsn):
    r = await Repositorio.conectar(dsn)
    yield r
    await r.cerrar()
