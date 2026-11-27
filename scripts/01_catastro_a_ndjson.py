"""Convierte los GML de edificios del Catastro (INSPIRE) a GeoJSON por lineas (WGS84).
Paso 'edificios': uso, ano, viviendas y superficie de cada edificio -> work/edificios.json
Paso 'partes': cada parte de edificio con su numero de plantas, unida a los datos de su edificio -> work/partes.ndjson
Lee el GML linea a linea (mucho mas rapido que un parser XML) y solo usa la libreria estandar."""
import sys, json, math, re
from pathlib import Path

paso, BASE, WORK = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])

# UTM huso 30N (ETRS89 ~ WGS84) -> lon/lat
a = 6378137.0; f = 1/298.257222101; k0 = 0.9996; e2 = f*(2-f); ep2 = e2/(1-e2)
e1 = (1-math.sqrt(1-e2))/(1+math.sqrt(1-e2)); lon0 = math.radians(-3)
MU = a*(1-e2/4-3*e2**2/64-5*e2**3/256)
J1, J2, J3, J4 = 3*e1/2-27*e1**3/32, 21*e1**2/16-55*e1**4/32, 151*e1**3/96, 1097*e1**4/512
sin, cos, tan, sqrt = math.sin, math.cos, math.tan, math.sqrt
def utm2ll(x, y):
    x -= 500000.0; mu = y/k0/MU
    p = mu + J1*sin(2*mu) + J2*sin(4*mu) + J3*sin(6*mu) + J4*sin(8*mu)
    s, c, t = sin(p), cos(p), tan(p)
    N1 = a/sqrt(1-e2*s*s); T1 = t*t; C1 = ep2*c*c; R1 = a*(1-e2)/(1-e2*s*s)**1.5; D = x/(N1*k0)
    lat = p - (N1*t/R1)*(D*D/2-(5+3*T1+10*C1-4*C1*C1-9*ep2)*D**4/24+(61+90*T1+298*C1+45*T1*T1-252*ep2-3*C1*C1)*D**6/720)
    lon = lon0 + (D-(1+2*T1+C1)*D**3/6+(5-2*C1+28*T1-3*C1*C1+8*ep2+24*T1*T1)*D**5/120)/c
    return [round(math.degrees(lon), 6), round(math.degrees(lat), 6)]

def ring(txt):
    v = txt.split()
    return [utm2ll(float(v[i]), float(v[i+1])) for i in range(0, len(v)-1, 2)]

val = re.compile(r">([^<]*)<")
def get(line):
    m = val.search(line); return m.group(1).strip() if m else ""
def toint(s):
    try: return int(float(s))
    except ValueError: return None

def lines(name):
    with open(BASE/name, encoding="iso-8859-1") as fh:
        yield from fh

if paso == "edificios":
    edif, cur, in_date = {}, None, False
    for ln in lines("A.ES.SDGC.BU.30030.building.gml"):
        if "<bu-ext2d:Building " in ln:
            cur = {"rc": ln.split('ES.SDGC.BU.')[-1].split('"')[0]}
        elif cur is None: continue
        elif "<bu-core2d:conditionOfConstruction>" in ln: cur["estado"] = get(ln)
        elif "<bu-core2d:end>" in ln or ("<bu-core2d:beginning>" in ln and "anio" not in cur):
            y = toint(get(ln)[:4]); 
            if y: cur["anio"] = y
        elif "<bu-ext2d:currentUse>" in ln: cur["uso"] = re.sub(r"^[0-9_]+", "", get(ln))
        elif "<bu-ext2d:numberOfDwellings>" in ln: cur["viv"] = toint(get(ln))
        elif "<bu-ext2d:numberOfBuildingUnits>" in ln: cur["uds"] = toint(get(ln))
        elif "<bu-ext2d:value " in ln: cur["sup"] = toint(get(ln))
        elif "</bu-ext2d:Building>" in ln:
            edif[cur.pop("rc")] = cur; cur = None
    json.dump(edif, open(WORK/"edificios.json", "w"), separators=(",", ":"))
    print("edificios:", len(edif))

elif paso == "partes":
    edif = json.load(open(WORK/"edificios.json"))
    n, cur, patches = 0, None, []
    with open(WORK/"partes.ndjson", "w") as fo:
        for ln in lines("A.ES.SDGC.BU.30030.buildingpart.gml"):
            if "<bu-ext2d:BuildingPart " in ln:
                pid = ln.split('ES.SDGC.BU.')[-1].split('"')[0]
                cur = {"rc": pid.split("_part")[0], "pl": 0, "sot": 0}; patches = []
            elif cur is None: continue
            elif "<gml:PolygonPatch>" in ln: patches.append([])
            elif "<gml:posList" in ln:
                r = ring(get(ln))
                if len(r) >= 4 and patches: patches[-1].append(r)
            elif "<bu-ext2d:numberOfFloorsAboveGround>" in ln: cur["pl"] = toint(get(ln)) or 0
            elif "<bu-ext2d:numberOfFloorsBelowGround>" in ln: cur["sot"] = toint(get(ln)) or 0
            elif "</bu-ext2d:BuildingPart>" in ln:
                ps = [p for p in patches if p]
                if ps:
                    cur.update(edif.get(cur["rc"], {}))
                    g = {"type": "Polygon", "coordinates": ps[0]} if len(ps) == 1 else {"type": "MultiPolygon", "coordinates": ps}
                    fo.write(json.dumps({"type": "Feature", "properties": cur, "geometry": g}, separators=(",", ":")) + "\n"); n += 1
                cur = None
    print("partes:", n)
