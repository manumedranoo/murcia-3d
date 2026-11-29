"""Paso 4: pone nombre a los edificios representativos (catedral, estadios, hospitales...) con OpenStreetMap.
Entrada: datos/murcia_osm.json (consulta Overpass, ver datos/consulta_osm.txt) y work/partes_precios.ndjson (paso 3).
Salida: work/partes_nombres.ndjson y web/data/edificios.pmtiles.  Necesita geopandas y tippecanoe.
Reglas: gana el polígono OSM más pequeño que contiene el edificio; los recintos grandes (hospital, campus...)
y los puntos solo nombran edificios no residenciales, para no poner "Clínica X" a un bloque de pisos."""
import json, subprocess, collections, geopandas as gpd
from shapely.geometry import shape, Polygon, MultiPolygon, Point
from shapely.ops import unary_union, polygonize

osm = json.load(open("datos/murcia_osm.json"))["elements"]
def nombre(t): return (t.get("name:es") or t.get("name") or "").strip()
def clase(t):
    for k in ("amenity", "leisure", "tourism", "historic", "shop", "office", "railway"):
        if k in t: return t[k]
    return t.get("building", "")
SKIP = {"memorial", "wayside_cross", "archaeological_site", "boundary_stone", "monument", "city_gate", "ruins"}
pols, pts = [], []
for e in osm:
    t = e.get("tags", {}); n = nombre(t); c = clase(t)
    if not n or c in SKIP: continue
    if c == "clinic" and not any(w in n for w in ("Centro de Salud", "Consultorio", "Hospital")): continue
    edif = "building" in t and t["building"] not in ("no",)
    if e["type"] == "node":
        pts.append({"nom": n, "geometry": Point(e["lon"], e["lat"])})
    elif e["type"] == "way" and "geometry" in e and len(e["geometry"]) >= 4:
        g = Polygon([(p["lon"], p["lat"]) for p in e["geometry"]])
        if g.is_valid and g.area > 0: pols.append({"nom": n, "edif": edif, "geometry": g})
    elif e["type"] == "relation":
        lines = [[(p["lon"], p["lat"]) for p in m["geometry"]] for m in e.get("members", []) if m.get("geometry") and m.get("role") == "outer"]
        from shapely.geometry import LineString
        g = unary_union(list(polygonize([LineString(l) for l in lines if len(l) > 1])))
        if not g.is_empty: pols.append({"nom": n, "edif": edif, "geometry": g})
P = gpd.GeoDataFrame(pols, crs=4326).to_crs(25830); P["area"] = P.area
P = P[P["area"] < 2_000_000]                       # fuera zonas enormes (parques regionales...)
P["recinto"] = ~P["edif"] & (P["area"] > 15000)    # recinto grande sin ser edificio
N = gpd.GeoDataFrame(pts, crs=4326).to_crs(25830)

rows, geoms = [], []
for l in open("work/partes_precios.ndjson"):
    f = json.loads(l); rows.append(f["properties"]); geoms.append(shape(f["geometry"]))
B = gpd.GeoDataFrame(rows, geometry=geoms, crs=4326).to_crs(25830)
B["resid"] = B["uso"] == "residential"
pt = B[["resid"]].copy(); pt = gpd.GeoDataFrame(pt, geometry=B.representative_point(), crs=25830)

j = gpd.sjoin(pt, P[["nom", "area", "recinto", "geometry"]], predicate="within")
j = j[~(j["recinto"] & j["resid"])].sort_values("area")
nom = j[~j.index.duplicated()]["nom"]
# puntos OSM dentro de un edificio no residencial sin nombre todavía
k = gpd.sjoin(N, B[["resid", "geometry"]], predicate="within")
k = k[~k["resid"]]
k = k[~k["index_right"].isin(nom.index)].drop_duplicates("index_right")
nom = nom.combine_first(k.set_index("index_right")["nom"])
B["nom"] = nom
# el resto de partes de la misma parcela catastral toma el nombre más repetido
porrc = B.dropna(subset=["nom"]).groupby("rc")["nom"].agg(lambda s: collections.Counter(s).most_common(1)[0][0])
B["nom"] = B["nom"].fillna(B["rc"].map(porrc))
print("partes con nombre:", B["nom"].notna().sum(), "parcelas:", B.dropna(subset=["nom"])["rc"].nunique())

with open("work/partes_nombres.ndjson", "w") as fo:
    for p, (l) in zip(B["nom"], open("work/partes_precios.ndjson")):
        f = json.loads(l)
        if isinstance(p, str): f["properties"]["nom"] = p
        fo.write(json.dumps(f, ensure_ascii=False, separators=(",", ":")) + "\n")
subprocess.run(["tippecanoe", "-q", "-o", "web/data/edificios.pmtiles", "-l", "edificios", "-Z14", "-z14", "--force",
                "--no-feature-limit", "--no-tile-size-limit", "--simplification=1", "-P", "work/partes_nombres.ndjson"], check=True)
