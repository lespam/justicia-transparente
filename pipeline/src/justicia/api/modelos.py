"""Modelos de respuesta de la API (Pydantic v2).

Solo exponen datos públicos: metadatos y texto enmascarado. Nunca el texto
original ni datos de auditoría.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class Fuente(BaseModel):
    id: str = Field(examples=["nl-penal"])
    entidad: str = Field(examples=["Nuevo León"])
    materia: str = Field(examples=["penal"])
    url_base: str
    sentencias: int
    ultima_publicacion: date | None


class SentenciaResumen(BaseModel):
    id: int
    fuente: str
    fecha_emision: date | None
    fecha_publicacion: date | None
    juez: str | None
    sentido_fallo: str | None
    delitos: list[str]
    procedimiento: str | None
    municipio: str | None
    num_paginas: int | None
    relevancia: float | None = Field(None, description="Solo cuando se busca con q")
    fragmento: str | None = Field(
        None, description="Extracto con las palabras buscadas entre <b></b>; solo con q")


class Sentencia(SentenciaResumen):
    expediente: str | None
    tipo_resolucion: str | None
    descripcion: str | None
    texto: str = Field(description="Texto con datos personales enmascarados")
    enmascarado: dict[str, int] = Field(
        description="Cuántos elementos se taparon, por tipo (PERSONA, DOMICILIO, …)")


class Pagina(BaseModel):
    total: int
    limite: int
    desplazamiento: int
    resultados: list[SentenciaResumen]


class Conteo(BaseModel):
    valor: str
    total: int


class Estadisticas(BaseModel):
    sentencias: int
    paginas: int
    por_sentido: list[Conteo]
    por_procedimiento: list[Conteo]
    delitos_frecuentes: list[Conteo]


class Salud(BaseModel):
    estado: str
    base_de_datos: bool
