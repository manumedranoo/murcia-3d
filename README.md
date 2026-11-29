# Murcia 3D

Mapa interactivo en 3D del parque de edificios de la ciudad de Murcia, con la renta media de cada sección censal.

- 81.608 edificios del Catastro con su altura (estimada a 3 m por planta).
- Colorea los edificios por renta de la sección, precio del alquiler, precio de venta, año de construcción, uso o número de plantas.
- Clic en un edificio o una sección para ver su ficha.

Abre el mapa con un color concreto añadiendo `#renta`, `#alquiler`, `#venta`, `#anio`, `#uso` o `#plantas` a la dirección.

## Datos
- Edificios: Dirección General del Catastro, INSPIRE Buildings (noviembre de 2025).
- Renta: INE, Atlas de distribución de renta de los hogares (2024 y 2020), y contornos de secciones censales a 1-1-2024.
- Alquiler: Ministerio de Vivienda, SERPAVI (2024, por sección censal).
- Venta: Consejo General del Notariado (últimos 12 meses, por código postal).
- Nombres de edificios: © OpenStreetMap (ODbL).
- Foto aérea: PNOA © Instituto Geográfico Nacional (CC BY 4.0).
- Mapa base: OpenFreeMap / © OpenStreetMap. Relieve: Mapzen / AWS Terrain Tiles.

Detalle de campos en [FUENTES.md](FUENTES.md). Los scripts que preparan los datos están en `scripts/`.

## Ver en local
```
python3 -m http.server 8000
```
y abre http://localhost:8000

Proyecto personal. Librerías: MapLibre GL JS (BSD-3) y PMTiles (BSD-3).
