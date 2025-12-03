import csv
import math
import sys

# ----------------------------------------------------------
# Uso:
#   python airport_nearby.py ICAO radio_nm
#
# Ejemplo:
#   python airport_neraby.py LLBG 1200
# ----------------------------------------------------------

if len(sys.argv) != 3:
    print("Uso: python airport_nearby.py ICAO radio_nm")
    sys.exit(1)

ICAO = sys.argv[1].upper()
RADIO_NM = float(sys.argv[2])

NM_TO_KM = 1.852
RADIO_KM = RADIO_NM * NM_TO_KM


# -----------------------------------------------------
# Función Haversine
# -----------------------------------------------------
def distancia_km(lat1, lon1, lat2, lon2):
    R = 6371.0  # Radio de la Tierra en km
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + \
        math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


# -----------------------------------------------------
# Leer airports.dat y encontrar el aeropuerto origen
# -----------------------------------------------------
aeropuertos = []
origen = None

try:
    f = open("airports.dat", encoding="utf-8")
except:
    print("ERROR: No se encuentra 'airports.dat'. Descárgalo desde:")
    print("https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat")
    sys.exit(1)

reader = csv.reader(f)
for row in reader:
    try:
        nombre = row[1]
        iata = row[4]
        icao = row[5].upper()
        lat = float(row[6])
        lon = float(row[7])

        # Si coincide el aeropuerto origen, guardamos las coordenadas
        if icao == ICAO:
            origen = {
                "lat": lat,
                "lon": lon,
                "nombre": nombre
            }

        aeropuertos.append({
            "icao": icao,
            "iata": iata,
            "nombre": nombre,
            "lat": lat,
            "lon": lon
        })
    except:
        pass

f.close()

# Verificar si encontramos el ICAO
if origen is None:
    print(f"ERROR: No se encontró el aeropuerto ICAO '{ICAO}' en airports.dat")
    sys.exit(1)

ORIG_LAT = origen["lat"]
ORIG_LON = origen["lon"]

# -----------------------------------------------------
# Calcular distancias
# -----------------------------------------------------
resultados = []

for a in aeropuertos:
    dist_km = distancia_km(ORIG_LAT, ORIG_LON, a["lat"], a["lon"])
    if dist_km <= RADIO_KM:
        resultados.append({
            "dist_km": round(dist_km, 1),
            "dist_nm": round(dist_km / NM_TO_KM, 1),
            "icao": a["icao"],
            "iata": a["iata"],
            "nombre": a["nombre"]
        })

# Ordenar de más cercano a más lejano
resultados.sort(key=lambda x: x["dist_km"])

# -----------------------------------------------------
# Mostrar resultados
# -----------------------------------------------------
print(f"\nAeropuertos dentro de {RADIO_NM} NM alrededor de {ICAO} - {origen['nombre']}")
print(f"Coordenadas: {ORIG_LAT}, {ORIG_LON}\n")

for r in resultados:
    print(f"{r['dist_nm']:>7} NM  |  {r['icao']:4}  {r['iata']:3}  - {r['nombre']}")

print(f"\nTotal: {len(resultados)} aeropuertos\n")
