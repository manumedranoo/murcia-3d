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

## Precios de vivienda (añadidos el 27/11/2026)
| Dato | Detalle | Fuente |
|---|---|---|
| Alquiler | Mediana €/m² al mes y alquiler mensual típico por sección censal, 2024 y 2020 (vivienda colectiva; si no hay dato, unifamiliar) | Ministerio de Vivienda (MIVAU), SERPAVI 2011-2024, contratos declarados a Hacienda (https://cdn.mivau.gob.es/portal-web-mivau/vivienda/serpavi/2026-03_09_bd_SERPAVI_2011-2024%20-%20DEFINITIVO%20WEB_v2.xlsx) |
| Venta | Precio medio €/m² de compraventas de vivienda en los últimos 12 meses, por código postal | Consejo General del Notariado, buscador de precio de vivienda (https://www.penotariado.com/inmobiliario/buscador-precio-vivienda). No tiene descarga: los 49 valores se copiaron a mano el 27/11/2026 en `datos/venta_cp_notariado.json` |
| Código postal de cada sección | Código postal mayoritario entre las calles de la sección | INE, callejero del censo electoral (enero 2026) |

Campos nuevos en `secciones_renta.geojson`: `alq_m2`, `alq_m2_20`, `alq_mes` (€), `alq_n` (nº de contratos), `alq_tipo`, `cp`, `venta_m2`. En los edificios: `alq_m2` y `venta_m2` (los de su sección). El código postal 30331 (una sección) no tiene dato de venta.
Se generan con `scripts/03_precios.py`.

## Nombres de edificios (añadidos el 29/11/2026)
Los edificios representativos (catedral, estadios, hospitales, colegios, iglesias, museos...) llevan su nombre en el campo `nom`, tomado de OpenStreetMap (© colaboradores de OpenStreetMap, licencia ODbL) con la consulta `datos/consulta_osm.txt` (respuesta en `datos/murcia_osm.json`, 29/11/2026). Se cruzan con las huellas del Catastro en `scripts/04_nombres_osm.py`: gana el polígono más pequeño que contiene el edificio, y los recintos grandes y los puntos solo nombran edificios no residenciales. Unas 690 parcelas tienen nombre.

## Pendiente
- Límites de barrios y pedanías.

## Precios de oferta (anuncios de portales, añadidos el 01/12/2026)
| Dato | Detalle | Fuente |
|---|---|---|
| Venta y alquiler en anuncios | Mediana del precio pedido en los anuncios, €/m² (venta) y €/m² al mes (alquiler), para 80 barrios y pedanías de Murcia, noviembre de 2026 | Fotocasa, *Índice de precio de la vivienda* (https://www.fotocasa.es/es/indice-precio-vivienda/murcia-capital/todas-las-zonas). Se leen sus páginas públicas de distrito una vez al mes (10 páginas); no se descargan anuncios uno a uno. Valores en `datos/fotocasa_barrios.json` |
| Límites de pedanías | Límites administrativos (admin_level 9 y 10) | © colaboradores de OpenStreetMap (ODbL), `datos/limites_osm.geojson`, 01/12/2026 |
| Centro de cada barrio urbano | Puntos `place=neighbourhood` | © colaboradores de OpenStreetMap, `datos/barrios_osm_puntos.json` |

Fotocasa no publica los límites de sus barrios, así que `scripts/05_precios_portales.py` asigna cada sección censal a una zona: en pedanías, por el límite de OpenStreetMap; en el casco urbano y Santiago y Zaraiche, al barrio con el centro más cercano. Juan Carlos I, Juan de Borbón y Ronda Sur no tienen punto en OSM y se sitúan a mano sobre su avenida. El reparto queda en `datos/secc_barrio_fotocasa.json` para revisarlo.
Campos nuevos en `secciones_renta.geojson`: `of_barrio`, `of_venta_m2`, `of_alq_m2`. Los edificios no llevan estos campos: la web los colorea por su sección (`secc`), así que no hace falta regenerar las teselas.
Limitaciones: es precio pedido, no precio final (suele estar por encima); en zonas con pocos anuncios Fotocasa repite el valor de zonas vecinas (sobre todo en alquiler). Baños y Mendigo, Barqueros, Carrascoy, Gea y Truyols y Los Martínez del Puerto tienen precio pero ninguna sección cae en ellas. Para actualizar: copiar los nuevos valores en `datos/fotocasa_barrios.json` y ejecutar `python3 scripts/05_precios_portales.py`.
