# 03c · API pública de consulta

Tercera parte del **Bloque 3**. Expone las sentencias indexadas con FastAPI.

---

## 1. Cómo correrla

```bash
pip install -e '.[api]'

# Usuario de solo lectura (una vez, como administrador de PostgreSQL)
psql -d justicia -c "CREATE ROLE api LOGIN PASSWORD 'cambiar' IN ROLE justicia_lectura"

API_DATABASE_URL=postgresql://api:cambiar@localhost/justicia \
    uvicorn justicia.api.app:app --reload
```

La documentación interactiva queda en `http://localhost:8000/docs`.

---

## 2. Endpoints

| Método y ruta | Qué devuelve |
| :--- | :--- |
| `GET /v1/salud` | Estado de la API y de la conexión a la base. |
| `GET /v1/fuentes` | Fuentes activas, con número de sentencias y última publicación. |
| `GET /v1/sentencias` | Búsqueda y filtros, paginados. |
| `GET /v1/sentencias/{id}` | Metadatos y texto enmascarado de una sentencia. |
| `GET /v1/estadisticas` | Totales por sentido del fallo, procedimiento y delito. |

### Parámetros de `/v1/sentencias`

| Parámetro | Ejemplo | Comportamiento |
| :--- | :--- | :--- |
| `q` | `feminicidio "perspectiva de género" -tentativa` | Búsqueda en el texto. Admite frases y exclusiones. Ignora acentos. Ordena por relevancia y devuelve un fragmento resaltado. |
| `fuente` | `nl-penal` | Fuente exacta. |
| `delito` | `robo` | Coincidencia parcial y sin acentos. |
| `sentido` | `condenatorio` | Sentido del fallo, sin importar mayúsculas. |
| `juez` | `cortes` | Coincidencia parcial y sin acentos. |
| `desde`, `hasta` | `2026-11-01` | Rango de fecha de emisión. |
| `limite`, `desplazamiento` | `20`, `0` | Paginación. Máximo 100 por página. |

### Ejemplo

```bash
curl "localhost:8000/v1/sentencias?q=feminicidio%20perspectiva%20de%20genero"
```

```json
{
  "total": 1, "limite": 20, "desplazamiento": 0,
  "resultados": [{
    "id": 6, "fuente": "nl-penal", "fecha_emision": "2026-11-05",
    "sentido_fallo": "CONDENATORIO", "delitos": ["FEMINICIDIO CALIFICADO"],
    "procedimiento": "juicio oral", "municipio": "Monterrey", "num_paginas": 60,
    "relevancia": 0.599,
    "fragmento": "Comete el delito de <b>feminicidio</b> quien prive de la vida a una mujer por razones de <b>género</b>…"
  }]
}
```

---

## 3. Decisiones de diseño

### 3.1 La API no entrega el PDF original

Los PDF del tribunal tienen nombres de particulares sin testar (ver [03b](03b-procesamiento.md)). Entregarlos anularía el enmascaramiento. La API solo publica el **texto enmascarado**.

### 3.2 Seguridad en dos capas

1. **Código:** las consultas solo leen el esquema `justicia`.
2. **Base de datos:** la API se conecta con un usuario del rol `justicia_lectura`, en modo de solo lectura. PostgreSQL rechaza cualquier lectura de `privado.texto_original` o de `solicitud_http`, aunque el código tuviera un error. Una prueba automática lo verifica.

### 3.3 asyncpg directo, sin SQLAlchemy

El Bloque 1 proponía SQLAlchemy. Se usó asyncpg directo, igual que el resto del pipeline: son pocas consultas y todas de lectura. Todo el SQL de la API está en `api/consultas.py`, con parámetros (`$1`, `$2`) para evitar inyección SQL.

---

## 4. Resultado con los datos reales

| Consulta | Resultado |
| :--- | :--- |
| `q=feminicidio perspectiva de genero` | 1 sentencia, con fragmento resaltado |
| `delito=robo&sentido=condenatorio` | 3 sentencias (robo con violencia, equiparable y calificado) |
| `/v1/estadisticas` | 19 sentencias, 514 páginas, 15 condenas, 3 absoluciones, 1 reformada |
| `limite=500` | 422 (máximo 100) |
| Sentencia inexistente | 404 |

---

## 5. Pendientes

- **Feed JSON/RSS y webhooks** (Bloque 1): para avisar de sentencias nuevas.
- **Límite de solicitudes por cliente:** se configura en el proxy del Bloque 4.
- **Paginación por cursor:** el desplazamiento se vuelve lento con millones de filas. Se evalúa en el Bloque 5.
- **Búsqueda semántica:** se agrega cuando existan los embeddings (Bloque 4).
