"""Paso 2: une cada parte de edificio con su seccion censal (y su renta) y genera las teselas.
Necesita: geopandas y tippecanoe.  Uso:  python3 02_unir_renta_y_teselas.py
Entrada: work/partes.ndjson (paso 1) y datos/secciones_renta.geojson. Salida: web/data/edificios.pmtiles"""
import json, subprocess, geopandas as gpd
from shapely.geometry import shape

rows, geoms = [], []
for l in open("work/partes.ndjson"):
    f = json.loads(l); rows.append(f["properties"]); geoms.append(shape(f["geometry"]))
g = gpd.GeoDataFrame(rows, geometry=geoms, crs=4326)
s = gpd.read_file("secciones_renta.geojson")[["CUSEC", "neta_pers_2024", "neta_hogar_2024", "geometry"]]
pts = g.copy(); pts["geometry"] = g.to_crs(25830).representative_point().to_crs(4326)
j = gpd.sjoin(pts, s, how="left", predicate="within"); j = j[~j.index.duplicated()]
g["secc"], g["renta_p"], g["renta_h"] = j["CUSEC"], j["neta_pers_2024"], j["neta_hogar_2024"]

with open("work/partes_web.ndjson", "w") as fo:
    for rec, geom in zip(g.drop(columns="geometry").to_dict("records"), g.geometry):
        p = {k: v for k, v in rec.items() if v is not None and v == v}
        for k in ("renta_p", "renta_h"):
            if k in p: p[k] = int(p[k])
        if p.get("pl", 0) > 30:            # 5 partes con 50-106 plantas: errores del Catastro
            p["pl_err"] = p["pl"]; p["pl"] = 1
        p["h"] = round(max(p.get("pl", 0), 1) * 3.0, 1)   # ~3 m por planta
        if p.get("sot") == 0: p.pop("sot")
        p.pop("estado", None); p.pop("uds", None)
        fo.write(json.dumps({"type": "Feature", "properties": p, "geometry": geom.__geo_interface__}, separators=(",", ":")) + "\n")

subprocess.run(["tippecanoe", "-q", "-o", "web/data/edificios.pmtiles", "-l", "edificios", "-Z14", "-z14", "--force",
                "--no-feature-limit", "--no-tile-size-limit", "--simplification=1", "-P", "work/partes_web.ndjson"], check=True)
