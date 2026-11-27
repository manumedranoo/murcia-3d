"""Paso 3: añade precios de vivienda a las secciones y a los edificios, y regenera las teselas.
- Alquiler: MIVAU, SERPAVI 2024 (mediana €/m²/mes por sección censal; vivienda colectiva, o unifamiliar si no hay dato).
- Venta: Notariado, precio medio €/m² de los últimos 12 meses por código postal
  (cada sección toma el código postal mayoritario de sus calles según el callejero del INE).
Entrada: datos/serpavi_murcia.json, datos/secc_cp.json, datos/venta_cp_notariado.json,
         datos/secciones_renta.geojson y work/partes_web.ndjson (paso 2).  Necesita tippecanoe."""
import json, subprocess

serp = json.load(open("datos/serpavi_murcia.json"))
cp = json.load(open("datos/secc_cp.json"))["cp"]
venta = json.load(open("datos/venta_cp_notariado.json"))["precio_m2"]

def precios(cusec):
    s, out = serp.get(cusec, {}), {}
    a = s.get("ALQM2_LV_M_VC_24")
    if a is None and s.get("ALQM2_LV_M_VU_24") is not None:
        a = s["ALQM2_LV_M_VU_24"]; out["alq_tipo"] = "unifamiliar"
    if a is not None: out["alq_m2"] = round(a, 2)
    if s.get("ALQM2_LV_M_VC_20") is not None: out["alq_m2_20"] = round(s["ALQM2_LV_M_VC_20"], 2)
    if s.get("ALQTBID12_M_VC_24") is not None: out["alq_mes"] = int(round(s["ALQTBID12_M_VC_24"]))
    if s.get("BI_ALVHEPCO_TVC_24") is not None: out["alq_n"] = int(s["BI_ALVHEPCO_TVC_24"])
    if cusec in cp:
        out["cp"] = cp[cusec]
        if cp[cusec] in venta: out["venta_m2"] = venta[cp[cusec]]
    return out

g = json.load(open("datos/secciones_renta.geojson"))
for f in g["features"]:
    f["properties"].update(precios(f["properties"]["CUSEC"]))
json.dump(g, open("datos/secciones_renta.geojson", "w"), ensure_ascii=False, separators=(",", ":"))

with open("work/partes_web.ndjson") as fi, open("work/partes_precios.ndjson", "w") as fo:
    for l in fi:
        f = json.loads(l); p = f["properties"]
        pr = precios(p.get("secc", ""))
        for k in ("alq_m2", "venta_m2"):            # en los edificios solo lo necesario para colorear
            if k in pr: p[k] = pr[k]
        fo.write(json.dumps(f, separators=(",", ":")) + "\n")

subprocess.run(["tippecanoe", "-q", "-o", "web/data/edificios.pmtiles", "-l", "edificios", "-Z14", "-z14", "--force",
                "--no-feature-limit", "--no-tile-size-limit", "--simplification=1", "-P", "work/partes_precios.ndjson"], check=True)
