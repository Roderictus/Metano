import itertools

import geopandas as gpd
from pystac_client import Client
from shapely.geometry import shape

# 1. Conectar a la API STAC de NASA (LPCLOUD aloja los datos de EMIT)
stac_url = "https://cmr.earthdata.nasa.gov/stac/LPCLOUD"
print(f"Conectando al catálogo: {stac_url}")
catalog = Client.open(stac_url)

# 2. Definir los parámetros espaciales y temporales
# Bounding Box aproximado de México: [min_lon, min_lat, max_lon, max_lat]
bbox_mexico = [-118.4, 14.5, -86.7, 32.7]

# Rango temporal de tu estudio
date_range = "2025-01-01/2025-12-31"

# Colección EMIT L2B metano (Nivel 2B). Usar V002 para fechas recientes:
# V001 (EMITL2BCH4ENH_001) solo llega hasta ~2024-11-30 y está decomisionada.
# V002 incluye datos en curso y granos distintos (mejora + incertidumbre + sensibilidad).
collection = "EMITL2BCH4ENH_002"

# Límite opcional para no descargar metadatos de miles de granos en una prueba (None = todos)
max_items = 50

print(f"Buscando detecciones de metano para {date_range}...")


def href_capa_mejora_ch4(item):
    """Localiza la URL del COG de metano (EMIT_L2B_CH4ENH); V002 no usa la clave genérica 'data'."""
    for key, asset in item.assets.items():
        if "EMIT_L2B_CH4ENH" in key and "CH4UNCERT" not in key and "CH4SENS" not in key:
            return asset.href
    return None


# 3. Realizar la búsqueda en el catálogo STAC
search = catalog.search(
    collections=[collection],
    bbox=bbox_mexico,
    datetime=date_range,
)

# 4. Obtener los items encontrados
item_iter = search.items()
if max_items is not None:
    item_iter = itertools.islice(item_iter, max_items)
items = list(item_iter)
print(f"Items encontrados: {len(items)}")

# 5. Convertir los resultados a un GeoDataFrame para análisis espacial
datos_metano = []

for item in items:
    geom = shape(item.geometry)
    datos_metano.append({
        "id_escena": item.id,
        "fecha_captura": item.datetime,
        "geometria": geom,
        "url_datos": href_capa_mejora_ch4(item),
    })

# Validar si hay datos antes de crear el GeoDataFrame
if len(datos_metano) > 0:
    gdf_metano = gpd.GeoDataFrame(datos_metano, geometry="geometria", crs="EPSG:4326")
    print("\n¡GeoDataFrame creado con éxito!")
    print(gdf_metano.head())
else:
    print("\nNo se pudo crear el GeoDataFrame porque no hay datos en la búsqueda.")
    print(
        "Sugerencia: Comprueba que el rango de fechas encaje con la colección "
        "(V002 tiene cobertura continua; V001 solo hasta ~noviembre de 2024). "
        "También puedes subir max_items o acotar bbox/fecha."
    )