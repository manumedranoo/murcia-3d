# Fuentes de datos del mapa de Murcia

| Fichero | Contenido | Fuente | Fecha de los datos |
|---|---|---|---|
| `secciones_renta.geojson` | 387 secciones censales del municipio de Murcia (código 30030) con su renta | Límites: INE, *Contornos de secciones censales* a 1-1-2024 (https://www.ine.es/prodyser/cartografia/seccionado_2024.zip). Renta: INE, *Atlas de distribución de renta de los hogares*, tabla 31115 (https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/31115.csv) | Renta de 2024 y de 2020 (para ver la evolución) |

## Campos de `secciones_renta.geojson`
- `CUSEC`: código de la sección (provincia + municipio + distrito + sección). `CDIS` distrito, `CSEC` sección.
- `neta_pers_AAAA`: renta neta media por persona (€)
- `neta_hogar_AAAA`: renta neta media por hogar (€)
- `bruta_pers_AAAA`, `bruta_hogar_AAAA`: lo mismo en bruto
- `media_uc_AAAA`, `mediana_uc_AAAA`: media y mediana por unidad de consumo
- `AAAA` = 2024 o 2020. Coordenadas en WGS84 (EPSG:4326), geometría ligeramente simplificada.

Una sección (de 387) no tiene dato de renta en 2024 (el INE lo oculta por secreto estadístico o la sección es nueva).

## Pendiente
- Edificios con número de plantas (Catastro INSPIRE): su servidor rechaza descargas desde la nube.
- Límites de barrios y pedanías.
- Precios de vivienda.
