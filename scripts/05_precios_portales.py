"""Paso 5: precios de oferta (anuncios de portales) por barrio y pedanía.
- Precios: índice de Fotocasa (mediana del precio pedido en sus anuncios), copiado de sus páginas públicas
  en datos/fotocasa_barrios.json (una lectura al mes; no se descargan anuncios uno a uno).
- Geografía: cada sección censal se asigna a una zona de Fotocasa:
  1) pedanías: la sección cae dentro del límite de la pedanía en OpenStreetMap (datos/limites_osm.geojson,
     admin_level 9 y 10, © colaboradores de OpenStreetMap, ODbL);
  2) casco urbano (y Santiago y Zaraiche): el barrio más cercano, tomando como centro de cada barrio
     su punto en OpenStreetMap (place=neighbourhood) o, si no lo hay, un punto de su avenida principal;
  3) resto: la zona con límite más cercana.
  Es una aproximación: Fotocasa no publica sus límites.
Salida: añade a data/secciones_renta.geojson los campos of_barrio, of_venta_m2, of_alq_m2
        y escribe datos/secc_barrio_fotocasa.json (sección -> zona) para revisarlo a mano.
No hace falta regenerar las teselas: la web colorea los edificios por su sección (campo secc)."""
import json, re, unicodedata
from shapely.geometry import shape, Point

def norm(s):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())

fc = json.load(open("datos/fotocasa_barrios.json"))
BARRIOS = fc["barrios"]
POR_NOMBRE = {norm(v["nombre"]): k for k, v in BARRIOS.items()}
# Nombres de OpenStreetMap que no coinciden literalmente con los de Fotocasa
ALIAS = {
    "Esparragal": "el-esparragal", "La Albatalía": "albatalia", "La Alberca": "alberca",
    "Alberca de las Torres": "alberca", "San Benito": "san-benito-patino", "Ermita de Patiño": "san-benito-patino",
    "Jerónimos y Avileses": "jeronimo-y-avileses", "Jerónimos y Avileses y Balsicas de Arriba": "jeronimo-y-avileses",
    "El Palmar o Lugar de Don Juan": "el-palmar", "Sangonera la Verde o Ermita Nueva": "sangonera-la-verde",
    "Guadalupe de Maciascoque": "guadalupe", "Javali Viejo o El Lugarico": "javali-viejo",
    "Los Garres": "garres-y-lages", "Lages": "garres-y-lages", "Lugar de Casillas o Ermita de Buendia": "casillas",
    "Carrascoy": "carrascoy-la-murta", "Valladolises": "valladolises-y-lo-jurado", "Lo Jurado": "valladolises-y-lo-jurado",
    "Lo Gea": "gea-y-truyols", "Huerta de Alquerías": "alquerias", "Huerta de Llano de Brujas": "llano-de-brujas",
    "Huerta de Monteagudo": "monteagudo", "Huerta de San Benito": "san-benito-patino", "Huerta de Santa Cruz": "santa-cruz",
    "Huerta de Santo Angel": "santo-angel", "Huerta del Raal": "el-raal", "Huerta del Rincon de Seca": "rincon-de-seca",
    "Huerta y Campo de Los Ramos": "los-ramos", "Casas de la Huerta de Era Alta": "era-alta",
}
URBANO = {"Murcia", "Santiago y Zaraiche"}   # zonas sin pedanía en Fotocasa: se reparten por barrios
# Centro de cada barrio urbano: punto place=neighbourhood de OSM (o avenida principal si OSM no lo tiene)
ANCLAS = [
    ("la-catedral", 37.9840, -1.1286), ("la-fama", 37.9890, -1.1186), ("la-paz", 37.9918, -1.1180),
    ("san-andres-san-antolin", 37.9877, -1.1356), ("san-anton", 37.9945, -1.1253), ("san-juan", 37.9850, -1.1230),
    ("san-lorenzo", 37.9875, -1.1270), ("san-miguel", 37.9898, -1.1306), ("san-nicolas", 37.9865, -1.1330),
    ("san-pedro", 37.9850, -1.1325), ("santa-catalina-san-bartolome", 37.9853, -1.1302), ("santa-eulalia", 37.9858, -1.1220),
    ("vistabella", 37.9825, -1.1175), ("el-ranero", 37.9985, -1.1469), ("la-flota", 37.9942, -1.1219),
    ("santa-maria-de-gracia", 37.9942, -1.1394), ("vistalegre", 37.9956, -1.1308),
    ("juan-carlos-i", 38.0040, -1.1360), ("juan-de-borbon", 38.0100, -1.1290),
    ("el-carmen", 37.9783, -1.1311), ("barriomar-la-purisima", 37.9790, -1.1420), ("infante-juan-manuel", 37.9760, -1.1180),
    ("ronda-sur", 37.9700, -1.1311), ("san-pio-x", 37.9745, -1.1290), ("santiago-el-mayor", 37.9790, -1.1230),
    ("espinardo", 38.0084, -1.1556),
]

def ancla_osm():
    """Sustituye las coordenadas aproximadas por las de OSM cuando existe el punto del barrio."""
    try:
        osm = json.load(open("datos/barrios_osm_puntos.json"))
    except FileNotFoundError:
        return ANCLAS
    pts = {}
    for e in osm:
        for n in re.split(r"\s+-\s+", e["name"]):
            pts.setdefault(norm(n), (e["lat"], e["lon"]))
    out = []
    for slug, lat, lon in ANCLAS:
        partes = [norm(p) for p in re.split(r"\s+-\s+", BARRIOS[slug]["nombre"])]
        hit = [pts[p] for p in partes if p in pts] or ([pts["vistaalegre"]] if slug == "vistalegre" and "vistaalegre" in pts else [])
        if hit: lat, lon = sum(h[0] for h in hit) / len(hit), sum(h[1] for h in hit) / len(hit)
        out.append((slug, lat, lon))
    return out

def zona_de(name):
    return ALIAS.get(name) or POR_NOMBRE.get(norm(name))

lim = json.load(open("datos/limites_osm.geojson"))["features"]
polys = [(f["properties"]["admin_level"], f["properties"]["name"], shape(f["geometry"])) for f in lim]
anclas = [(s, Point(lon, lat)) for s, lat, lon in ancla_osm()]

g = json.load(open("data/secciones_renta.geojson"))
asign, metodo = {}, {}
for f in g["features"]:
    pr = f["properties"]; pt = shape(f["geometry"]).representative_point()
    dentro = [(lvl, name, pg) for lvl, name, pg in polys if pg.contains(pt)]
    cand = sorted([(lvl, zona_de(name)) for lvl, name, pg in dentro if zona_de(name)])  # nivel 10 antes que 9
    if cand:
        z, m = cand[0][1], "límite OSM"
    elif not dentro or any(name in URBANO for _, name, _ in dentro):
        z, m = min(anclas, key=lambda a: a[1].distance(pt))[0], "barrio más cercano"
    else:
        z = min(((pg.distance(pt), zona_de(name)) for _, name, pg in polys if zona_de(name)))[1]; m = "zona más cercana"
    asign[pr["CUSEC"]] = z; metodo[m] = metodo.get(m, 0) + 1
    b = BARRIOS[z]
    pr.update({"of_barrio": b["nombre"], "of_venta_m2": round(b["venta_m2"]), "of_alq_m2": round(b["alq_m2"], 1)})

json.dump(g, open("data/secciones_renta.geojson", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"fuente": "scripts/05_precios_portales.py", "seccion_a_zona": asign}, open("datos/secc_barrio_fotocasa.json", "w"), ensure_ascii=False, indent=0)
usadas = set(asign.values())
print("Secciones:", len(asign), metodo)
print("Zonas de Fotocasa sin ninguna sección:", sorted(set(BARRIOS) - usadas))
