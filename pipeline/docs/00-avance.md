# 00 · Avance del proyecto

Dónde estamos y hacia dónde vamos. Actualizado el 2026-11-27.

```mermaid
flowchart LR
    B1["<b>Bloque 1</b><br/>Arquitectura"]
    B2["<b>Bloque 2</b><br/>Esquema SQL"]
    B3a["<b>3a</b> Cosecha<br/>Nuevo León"]
    B3b["<b>3b</b> Texto, metadatos<br/>y enmascaramiento"]
    B3c["<b>3c</b> API FastAPI"]
    B4["<b>Bloque 4</b><br/>Orquestación"]
    B5["<b>Bloque 5</b><br/>Mantenimiento y escala"]

    B1 --> B2 --> B3a --> B3b --> B3c --> B4 --> B5

    B4 --- B4d["• Prefect: corridas nocturnas<br/>• docker-compose<br/>• MinIO (AlmacenS3)<br/>• OCR (OCRmyPDF)<br/>• pgvector 0.7+ y embeddings"]
    B5 --- B5d["• Carga histórica: 25,257 sentencias NL<br/>• Más estados (adaptadores)<br/>• Reintento de fallidas y URLs vencidas<br/>• Monitoreo y alertas<br/>• Particiones y paginación por cursor"]

    classDef hecho fill:#d1fae5,stroke:#059669,color:#064e3b
    classDef actual fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:3px
    classDef siguiente fill:#f3f4f6,stroke:#9ca3af,color:#374151,stroke-dasharray:4
    classDef nota fill:#ffffff,stroke:#d1d5db,color:#4b5563
    class B1,B2,B3a,B3b hecho
    class B3c actual
    class B4,B5 siguiente
    class B4d,B5d nota
```

Verde: terminado. Azul: recién terminado (3c). Gris: siguiente.

---

## Estado por bloque

| Bloque | Estado | Resultado | Documento |
| :--- | :--- | :--- | :--- |
| 1 · Arquitectura | Terminado | Diseño, stack y política de cosecha responsable | [01](01-arquitectura.md) |
| 2 · Esquema SQL | Terminado | 2 migraciones: tablas, cola, búsqueda, roles | [02](02-esquema.md) |
| 3a · Cosecha | Terminado | 20 sentencias reales descubiertas y descargadas | [03a](03a-cosecha.md) |
| 3b · Procesamiento | Terminado | 19 indexadas, 1 en revisión; ~2,000 nombres tapados | [03b](03b-procesamiento.md) |
| 3c · API | Terminado | 5 endpoints; búsqueda sin acentos; rol de solo lectura | [03c](03c-api.md) |
| 4a · Reconocimiento de estados | En curso | 8 portales con sentencias; 19 inalcanzables desde la nube | [04](04-reconocimiento-estados.md) |
| 4 · Orquestación | Siguiente | Corridas automáticas en contenedores | — |
| 5 · Mantenimiento | Pendiente | Carga histórica, más estados, monitoreo | — |

**Pruebas:** 49 automáticas (unidades, portal falso, PostgreSQL real y API).

---

## Decisiones abiertas

1. **Licencia del modelo spaCy** (GPL-3.0): validar si es compatible con el uso previsto.
2. **Reporte al Poder Judicial de Nuevo León** sobre el testado incompleto de sus PDF.
3. **Revisión humana** de una muestra de textos enmascarados.
