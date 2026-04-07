import pyvips
import os

def convertir_svs_a_deepzoom(archivo_entrada, carpeta_salida):
    try:
        print(f"Cargando archivo: {archivo_entrada}...")
        
        # Cargamos la imagen SVS
        # access='sequential' ayuda a no saturar la RAM
        image = pyvips.Image.new_from_file(archivo_entrada, access='sequential')
        
        # Nombre base para el archivo .dzi
        nombre_base = os.path.splitext(os.path.basename(archivo_entrada))[0]
        ruta_completa_salida = os.path.join(carpeta_salida, nombre_base)

        print("Iniciando conversión a Deep Zoom (esto puede tardar)...")
        
        # dzsave genera el .dzi y la carpeta _files
        # overlap=1 y tile_size=256 son estándares de OpenSeadragon
        image.dzsave(ruta_completa_salida)

        print(f"¡Éxito! Archivos generados en: {carpeta_salida}")
        print(f"Archivo principal: {nombre_base}.dzi")

    except Exception as e:
        print(f"Error en la conversión: {e}")

# --- CONFIGURACIÓN ---
archivo_svs = "CMU-1.svs"  # El que descargaste
directorio_destino = "./output_demo"

if not os.path.exists(directorio_destino):
    os.makedirs(directorio_destino)

convertir_svs_a_deepzoom(archivo_svs, directorio_destino)