import ee
import geemap

# 1. Autenticación e Inicialización
# Si es tu primera vez, esto abrirá una ventana en tu navegador para dar permisos a tu cuenta de Google.
import ee
import datetime
import time # To potentially add delays if needed, though usually not necessary

# --- Authentication/Initialization ---
try:
    ee.Initialize()
except Exception as e:
    print(f"Earth Engine initialization failed: {e}")
    print("Attempting authentication...")
    ee.Authenticate() # Trigger the authentication flow
    ee.Initialize() # Try initializing again after authentication

# 2. Obtener el límite de México (¡Sin subir shapefiles!)
# Usamos el catálogo LSIB (Large Scale International Boundary) Simplificado
paises = ee.FeatureCollection('USDOS/LSIB_SIMPLE/2017')
mexico = paises.filter(ee.Filter.eq('country_na', 'Mexico'))

# 3. Llamar a la colección de Metano de EMIT (NASA) en GEE
# Usamos el producto de Nivel 2B: Complejos de plumas estimadas
coleccion_metano = ee.ImageCollection('NASA/EMIT/L2B/CH4PLM')

# 4. Filtrar por fecha (2025) y por el área de México
metano_mexico_2025 = (coleccion_metano
                      .filterBounds(mexico)
                      .filterDate('2025-01-01', '2025-12-31'))

# Contar cuántas imágenes (escenas de pasada del satélite) se encontraron
num_imagenes = metano_mexico_2025.size().getInfo()
print(f"Se encontraron {num_imagenes} escenas de EMIT sobre México en 2025.")

# 5. Crear un mosaico con la máxima concentración detectada en el año
# Esto es ideal para encontrar a los "Top Emitters"
metano_max = metano_mexico_2025.select('ch4_plume_enhancement').max().clip(mexico)

# 6. Visualización Interactiva con Geemap
# Creamos el mapa centrado en México
Map = geemap.Map(center=[23.6345, -102.5528], zoom=5)
Map.add_basemap('SATELLITE')

# Parámetros visuales para la pluma de metano (colores cálidos)
vis_params = {
    'min': 0,
    'max': 1500, # ppm x metro (ajusta según los valores reales que observes)
    'palette': ['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']
}

# Añadir capas al mapa
Map.addLayer(mexico, {'color': 'white', 'fillColor': '00000000'}, 'Frontera México')
Map.addLayer(metano_max, vis_params, 'Máxima Detección de Metano 2025')

# Mostrar el mapa (si estás en Jupyter Notebook)
Map