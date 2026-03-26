import os
import shutil
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("PC-Cleaner")

# Carpeta de archivos temporales de Windows
TEMP_PATH = os.environ.get('TEMP')

@mcp.tool()
def get_temp_size() -> str:
    """Calcula cuánto espacio ocupan los archivos temporales."""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(TEMP_PATH):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.exists(fp):
                total_size += os.path.getsize(fp)
    return f"Tienes {total_size / (1024*1024):.2f} MB de archivos basura."

@mcp.tool()
def listar_archivos_temp() -> str:
    """Lista los archivos en la carpeta temporal y muestra su tamaño total."""
    temp_path = os.environ.get('TEMP')
    if not temp_path or not os.path.exists(temp_path):
        return "No se encontró la carpeta temporal."

    lista_detallada = []
    tamano_total = 0

    try:
        # Usamos scandir para obtener objetos con más info
        with os.scandir(temp_path) as entries:
            for entry in entries:
                try:
                    info = entry.stat()
                    tamano_mb = info.st_size / (1024 * 1024)
                    tamano_total += info.st_size
                    # Guardamos el nombre y tamaño de los primeros 20 para no saturar el chat
                    if len(lista_detallada) < 20:
                        lista_detallada.append(f"- {entry.name} ({tamano_mb:.2f} MB)")
                except Exception:
                    continue # Ignorar archivos que no den permiso de lectura
    except Exception as e:
        return f"Error al leer la carpeta: {str(e)}"

    resumen = f"Total en TEMP: {tamano_total / (1024 * 1024):.2f} MB\n"
    detalles = "\n".join(lista_detallada)
    
    return f"{resumen}\nPrimeros elementos:\n{detalles}\n..."

@mcp.tool()
def empty_temp_folder() -> str:
    """Borra el contenido de la carpeta temporal del usuario en Windows."""
    temp_path = os.environ.get('TEMP')
    files_deleted = 0
    errors = 0

    if not temp_path or not os.path.exists(temp_path):
        return "No se pudo encontrar la ruta de la carpeta temporal."

    # Iteramos sobre todo lo que hay en %TEMP%
    for item in os.listdir(temp_path):
        item_path = os.path.join(temp_path, item)
        try:
            if os.path.isfile(item_path) or os.path.islink(item_path):
                os.unlink(item_path) # Borra archivo o enlace simbólico
                files_deleted += 1
            elif os.path.isdir(item_path):
                shutil.rmtree(item_path) # Borra carpeta y todo su contenido
                files_deleted += 1
        except Exception as e:
            # Es normal que algunos archivos no se puedan borrar si están en uso
            errors += 1
            continue

    return f"Limpieza completada. Se eliminaron {files_deleted} elementos. ({errors} no pudieron borrarse porque están en uso)."

mcp.run();