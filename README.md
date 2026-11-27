# Justicia Transparente

[**English**](#english) | [**Español**](#español)

---

## English

### Project Overview
**Justicia Transparente** promotes access to justice through transparency and the structured analysis of public court rulings.

It began as a project of **Datalab ITAM**, an interdisciplinary group of students from the **Instituto Tecnológico Autónomo de México (ITAM)**. That original project is archived at [`DatalabITAM/justicia-transparente`](https://github.com/DatalabITAM/justicia-transparente). This repository is its **independent continuation**, maintained by [Leslie Brenes](https://github.com/lespam).

This repository maintains a centralized database designed to extract, organize, and analyze rulings published by the Judiciary across all Mexican States. Our objective is to audit how justice is administered in Mexico and identify data-driven improvements for the national legal system.

### Technical Documentation & Data Acquisition
The data collection lifecycle is managed via automated web scraping. Implementation details, logic, and source code are documented in the following resource:
* [**Web Scraping Implementation (Jupyter Notebook)**](https://github.com/lespam/justicia-transparente/blob/gh-pages/webScraping/webScrap.ipynb) — original 2021 version.

### Production Pipeline (`pipeline/`)
A new pipeline harvests, processes, indexes and publishes rulings from the 32 state Judiciaries. It currently covers Nuevo León (criminal matters).
* [**00 · Progress**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/00-avance.md): where the project is and what comes next.
* [**01 · Architecture**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/01-arquitectura.md): data flow, technology stack and design decisions.
* [**02 · Database schema**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/02-esquema.md): PostgreSQL tables, work queue and Spanish full-text search.
* [**03a · Harvesting**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03a-cosecha.md): incremental scraper with a responsible-harvesting policy.
* [**03b · Processing**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03b-procesamiento.md): text extraction, metadata and masking of personal data.
* [**03c · API**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03c-api.md): public search API (FastAPI).

Documentation is in Spanish.

### Repository Assets
* [**Original Website (archived)**](https://datalabitam.github.io/justicia-transparente/): Datalab ITAM project page.
* [**Main Dataset (CSV)**](https://github.com/lespam/justicia-transparente/blob/gh-pages/web_poder_judicial_por_estado.csv): Core database containing URLs and judicial metadata.

#### Database Schema
The dataset is structured according to the **State Geostatistical Areas (AGEE)** index by INEGI.

| Column Name | Description | Data Type |
| :--- | :--- | :--- |
| **Clave de AGEE** | Unique numeric identifier for the state (INEGI). | Integer |
| **Nombre de AGEE** | Official name of the Mexican State. | String |
| **Website** | Official State Government URL. | URL |
| **Website del Poder Judicial** | Specific Judiciary portal URL for scraping. | URL |
| **Población** | State population context. | Integer |
| **Última actualización** | Timestamp of the last verified record update. | Date (YYYY-MM-DD) |

### Collaborative Maintenance & Version Control
To maintain data integrity, all contributors must follow these protocols when identifying inconsistencies or outdated records:
1. Submit a **Pull Request (PR)** titled: `Solicitación para actualizar información`.
2. Ensure the `Última actualización` column is updated to the current date for all modified rows.
3. Provide a technical description of the changes in the PR comments.

### Team & Credits
* **Maintainer (independent continuation):** [Leslie Brenes](https://github.com/lespam)

**Original team — Datalab ITAM:**
* **Project Lead & Admin:** Leslie Brenes
* **Lead Scraping Contributor:** Federico Domínguez
* **Conceptual Design:** Valentina Mancera
* **Data Research:** [Emilio Camargo Espinosa](mailto:emilio.camargo@itam.mx)
* **Technical Contributors:** [David Veloz](mailto:david.velozs@outlook.com), [Arturo Lier](mailto:lierarturo@gmail.com), [Fernando Gómez](mailto:fernadogomez210398@gmail.com), [Ricardo](mailto:ricardobenacres@gmail.com), [Victor Amaya](mailto:amayalvictor@hotmail.com), Yosshua Cisneros, svillarreal98, and Raquel.

### License & Credits
This repository is an independent continuation maintained by Leslie Brenes. It is based on the original **Datalab ITAM** project, which remains archived at [`DatalabITAM/justicia-transparente`](https://github.com/DatalabITAM/justicia-transparente).
* Any use of this work must credit the **Datalab ITAM – Justicia Transparente Team** for the original project.
* The new code in `pipeline/` is licensed under [Apache 2.0](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/LICENSE). See also [`NOTICE`](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/NOTICE).
* Contact: leslie@dollarscholars.org

---

## Español

### Descripción del Proyecto
**Justicia Transparente** busca fomentar el acceso a la justicia a través de la transparencia y el análisis de sentencias públicas.

Nació como un proyecto del **Datalab ITAM**, un grupo interdisciplinario de estudiantes del **Instituto Tecnológico Autónomo de México (ITAM)**. Ese proyecto original está archivado en [`DatalabITAM/justicia-transparente`](https://github.com/DatalabITAM/justicia-transparente). Este repositorio es su **continuación independiente**, mantenida por [Leslie Brenes](https://github.com/lespam).

A través de esta base de datos, pretendemos extraer, organizar y analizar las sentencias publicadas por los Poderes Judiciales de cada Estado de la República para entender cómo se juzga en México y qué se tiene que mejorar para crear un país más justo.

### Documentación Técnica y Adquisición de Datos
El proceso de recopilación de datos se realiza mediante web scraping. Puedes consultar los detalles de la arquitectura, lógica e implementación en el siguiente archivo:
* [**Documentación de Web Scraping (Jupyter Notebook)**](https://github.com/lespam/justicia-transparente/blob/gh-pages/webScraping/webScrap.ipynb): versión original de 2021.

### Pipeline de Producción (`pipeline/`)
Un pipeline nuevo cosecha, procesa, indexa y publica sentencias de los 32 Poderes Judiciales estatales. Hoy cubre Nuevo León (materia penal).
* [**00 · Avance**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/00-avance.md): dónde está el proyecto y qué sigue.
* [**01 · Arquitectura**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/01-arquitectura.md): flujo de datos, stack tecnológico y decisiones de diseño.
* [**02 · Esquema de base de datos**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/02-esquema.md): tablas de PostgreSQL, cola de trabajo y búsqueda en español.
* [**03a · Cosecha**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03a-cosecha.md): scraper incremental con política de cosecha responsable.
* [**03b · Procesamiento**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03b-procesamiento.md): extracción de texto, metadatos y enmascaramiento de datos personales.
* [**03c · API**](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/docs/03c-api.md): API pública de búsqueda (FastAPI).

### Recursos del Repositorio
* [**Sitio original (archivado)**](https://datalabitam.github.io/justicia-transparente/): página del proyecto de Datalab ITAM.
* [**Base de Datos (CSV)**](https://github.com/lespam/justicia-transparente/blob/gh-pages/web_poder_judicial_por_estado.csv): Archivo `web_poder_judicial_por_estado.csv` con los registros maestros.

#### Estructura de la Base de Datos (Schema)
Esta base de datos sigue el índice de **Áreas Geoestadísticas Estatal (AGEE)** del INEGI.

| Nombre de Columna | Descripción | Tipo de Dato |
| :--- | :--- | :--- |
| **Clave de AGEE** | Identificador numérico único del estado (INEGI). | Entero |
| **Nombre de AGEE** | Nombre oficial de la entidad federativa. | Texto |
| **Website** | URL oficial del Gobierno del Estado. | URL |
| **Website del Poder Judicial** | URL del portal judicial para la extracción de datos. | URL |
| **Población** | Contexto demográfico del estado. | Entero |
| **Última actualización** | Fecha de la última verificación o cambio en el registro. | Fecha (AAAA-MM-DD) |

### Gestión de Colaboración y Control de Versiones
Para garantizar la persistencia y veracidad de la información a través del tiempo, cualquier modificación debe seguir este flujo:
1. Solicitar un **Pull Request (PR)**.
2. El PR debe contar obligatoriamente con la fecha actualizada en la columna `Última actualización`. 
3. El título debe ser: `Solicitación para actualizar información`, incluyendo una descripción técnica de los cambios.

### Equipo y Créditos
* **Mantenedora (continuación independiente):** [Leslie Brenes](https://github.com/lespam)

**Equipo original — Datalab ITAM:**
* **Líder de Proyecto y Admin:** Leslie Brenes
* **Contribuidor Principal (Scraping):** Federico Domínguez
* **Diseño Conceptual:** Valentina Mancera
* **Investigación de Datos:** [Emilio Camargo Espinosa](mailto:emilio.camargo@itam.mx)
* **Colaboradores Técnicos:** [David Veloz](mailto:david.velozs@outlook.com), [Arturo Lier](mailto:lierarturo@gmail.com), [Fernando Gómez](mailto:fernadogomez210398@gmail.com), [Ricardo](mailto:ricardobenacres@gmail.com), [Victor Amaya](mailto:amayalvictor@hotmail.com), Yosshua Cisneros, svillarreal98 y Raquel.

### Licencia y Créditos
Este repositorio es una continuación independiente mantenida por Leslie Brenes. Se basa en el proyecto original del **Datalab ITAM**, que queda archivado en [`DatalabITAM/justicia-transparente`](https://github.com/DatalabITAM/justicia-transparente).
* Todo uso de este trabajo debe dar crédito al **Datalab ITAM – Equipo de Justicia Transparente** por el proyecto original.
* El código nuevo de `pipeline/` tiene licencia [Apache 2.0](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/LICENSE). Ver también [`NOTICE`](https://github.com/lespam/justicia-transparente/blob/claude/justicia-transparente-v2elom/pipeline/NOTICE).
* Contacto: leslie@dollarscholars.org
