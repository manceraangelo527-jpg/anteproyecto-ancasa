from datetime import datetime
from pathlib import Path
import json


CARPETA_PARTIDAS = Path(__file__).resolve().parent.parent / "partidas_guardadas"


def asegurar_carpeta_partidas() -> Path:
    CARPETA_PARTIDAS.mkdir(parents=True, exist_ok=True)
    return CARPETA_PARTIDAS


def listar_partidas_txt() -> list[str]:
    carpeta = asegurar_carpeta_partidas()
    archivos = sorted(
        carpeta.glob("*.txt"),
        key=lambda ruta: ruta.stat().st_mtime,
        reverse=True,
    )
    return [archivo.name for archivo in archivos]


def existe_guardado() -> bool:
    return len(listar_partidas_txt()) > 0


def _formatear_datos_txt(payload: dict) -> str:
    # Guarda en formato .txt legible y estructurado (JSON interno dentro del .txt)
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _parsear_datos_txt(contenido: str) -> dict | None:
    try:
        datos = json.loads(contenido)
        if isinstance(datos, dict) and "estado" in datos:
            return datos
    except json.JSONDecodeError:
        pass
    return None


def guardar_partida(
    estado: dict,
    escena_actual_id: str,
    es_autosave: bool = False,
    nombre_archivo: str | None = None,
) -> str:
    carpeta = asegurar_carpeta_partidas()

    if nombre_archivo:
        nombre_limpio = Path(nombre_archivo).name
        if not nombre_limpio.endswith(".txt"):
            nombre_limpio += ".txt"
    else:
        marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefijo = "autosave" if es_autosave else "partida"
        nombre_limpio = f"{prefijo}_{marca_tiempo}.txt"

    ruta_archivo = carpeta / nombre_limpio
    payload = {
        "estado": estado,
        "escena_actual_id": escena_actual_id,
        "es_autosave": es_autosave,
        "guardado_en": datetime.now().isoformat(timespec="seconds"),
    }

    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        archivo.write(_formatear_datos_txt(payload))

    return nombre_limpio


def cargar_partida(nombre_archivo: str | None = None) -> dict | None:
    carpeta = asegurar_carpeta_partidas()
    archivos = listar_partidas_txt()
    if not archivos:
        return None

    objetivo = nombre_archivo if nombre_archivo else archivos[0]
    ruta_archivo = carpeta / Path(objetivo).name
    if not ruta_archivo.exists():
        return None

    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        contenido = archivo.read()

    return _parsear_datos_txt(contenido)