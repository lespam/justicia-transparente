# 04 · Reconocimiento de los 32 portales

Primer paso para cosechar todos los estados: saber si cada portal publica sentencias y cómo.

- **Fecha:** 2026-12-06.
- **Herramienta:** `python -m justicia.reconocimiento ../web_poder_judicial_por_estado.csv salida.json`
- **Cortesía:** robots.txt, la portada y como máximo 3 páginas candidatas por estado, con el mismo gateway del pipeline.

---

## 1. Resumen

| Resultado | Estados |
| :--- | :--- |
| Con sentencias públicas encontradas | 8 (Nuevo León ya tiene adaptador) |
| Responden, sin enlace evidente | 5 |
| No responden desde la nube | 19 |
| Rechazan la conexión (403) | 1 (Ciudad de México) |

**Hallazgo principal:** 19 portales no aceptan conexiones desde el servidor en la nube donde se desarrolla el proyecto. Es común que sitios de gobierno bloqueen IPs extranjeras o de centros de datos. **Hay que repetir el reconocimiento desde una computadora en México.** Esto también define dónde debe correr la cosecha en producción.

**Jalisco usa captcha.** Un captcha indica que el portal no quiere acceso automatizado. No se evade: se excluye de la cosecha y, si interesa, se pide acceso al tribunal.

---

## 2. Detalle por estado

| Clave | Estado | Resultado | Detalle |
| :--- | :--- | :--- | :--- |
| 1 | Aguascalientes | Responde | Sin enlace evidente en la portada; revisar a mano |
| 2 | Baja California | Con sentencias públicas | [Portal de versiones públicas](https://versionespublicas.pjbc.gob.mx/Sentencia) · Por revisar formato |
| 3 | Baja California Sur | Con sentencias públicas | [Buscador ASP.NET](https://e-tribunalbcs.mx/AccesoLibre/SentenciasPublicasBusqueda.aspx) · Parecido a Nuevo León |
| 4 | Campeche | Responde | Sin enlace evidente en la portada; revisar a mano |
| 5 | Coahuila de Zaragoza | Inalcanzable desde la nube | Revisar desde México |
| 6 | Colima | Responde | Sin enlace evidente en la portada; revisar a mano |
| 7 | Chiapas | Con sentencias públicas | [Versiones públicas](https://www.poderjudicialchiapas.gob.mx/versionespublicaspje) · Por revisar formato |
| 8 | Chihuahua | Inalcanzable desde la nube | Revisar desde México |
| 9 | Ciudad de México | Rechaza (403) | Revisar desde México |
| 10 | Durango | Inalcanzable desde la nube | Revisar desde México |
| 11 | Guanajuato | Responde | Sin enlace evidente en la portada; revisar a mano |
| 12 | Guerrero | Inalcanzable desde la nube | Revisar desde México |
| 13 | Hidalgo | Inalcanzable desde la nube | Revisar desde México |
| 14 | Jalisco | Con sentencias públicas | [Portal con captcha](https://publicacionsentencias.stjjalisco.gob.mx) · **No se cosecha**: captcha |
| 15 | México | Inalcanzable desde la nube | Revisar desde México |
| 16 | Michoacán de Ocampo | Inalcanzable desde la nube | Revisar desde México |
| 17 | Morelos | Inalcanzable desde la nube | Revisar desde México |
| 18 | Nayarit | Responde | Sin enlace evidente en la portada; revisar a mano |
| 19 | Nuevo León | Con sentencias públicas | [Listado ASP.NET](https://www.pjenl.gob.mx/SentenciasPublicas/) · **Adaptador listo** |
| 20 | Oaxaca | Inalcanzable desde la nube | Revisar desde México |
| 21 | Puebla | Inalcanzable desde la nube | Revisar desde México |
| 22 | Querétaro | Inalcanzable desde la nube | Revisar desde México |
| 23 | Quintana Roo | Inalcanzable desde la nube | Revisar desde México |
| 24 | San Luis Potosí | Inalcanzable desde la nube | Revisar desde México |
| 25 | Sinaloa | Inalcanzable desde la nube | Revisar desde México |
| 26 | Sonora | Con sentencias públicas | [Publicación de sentencias](https://adison.stjsonora.gob.mx/Publicacion/Sentencia/) · Tiene documentos enlazados |
| 27 | Tabasco | Con sentencias públicas | [Versiones públicas](https://tsj-tabasco.gob.mx/sentencias-version-publica/) · Por revisar formato |
| 28 | Tamaulipas | Inalcanzable desde la nube | Revisar desde México |
| 29 | Tlaxcala | Inalcanzable desde la nube | Revisar desde México |
| 30 | Veracruz de Ignacio de la Llave | Inalcanzable desde la nube | Revisar desde México |
| 31 | Yucatán | Inalcanzable desde la nube | Revisar desde México |
| 32 | Zacatecas | Con sentencias públicas | [Sistema de consulta](https://apps.pjzac.gob.mx/SistemaConsultaSentenciasPublicas/) · Por revisar formato |

---

## 3. Siguientes pasos

1. Repetir el reconocimiento desde una computadora en México.
2. Revisar a mano los portales que responden sin enlace evidente.
3. Escribir adaptadores en orden de facilidad, empezando por los portales parecidos al de Nuevo León (Baja California Sur).
4. Cada adaptador nuevo se prueba con **una página** del listado, igual que Nuevo León.
