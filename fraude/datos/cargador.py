"""Lectura y escritura de archivos de operaciones: CSV, JSON y Parquet (RF02, RF12).

El formato se decide por la extensión del archivo. Cualquier problema de lectura o
escritura se informa como ``ErrorDatos``, de modo que el sistema no se cae.
"""
import logging
from pathlib import Path

import pandas as pd

from fraude.excepciones import ErrorDatos

registro = logging.getLogger(__name__)
FORMATOS = (".csv", ".json", ".parquet")


def leer(ruta: str) -> pd.DataFrame:
    """Lee un archivo de operaciones.

    Parámetros:
        ruta: ubicación del archivo (.csv, .json o .parquet).

    Devuelve:
        DataFrame con las operaciones; ``fecha_hora`` ya viene como fecha.

    Lanza:
        ErrorDatos: si el archivo no existe, el formato no se soporta o el contenido no se puede leer.
    """
    p = Path(ruta)
    if not p.exists():
        raise ErrorDatos(f"No existe el archivo: {ruta}")
    if p.suffix not in FORMATOS:
        raise ErrorDatos(f"Formato no soportado: {p.suffix} (use {', '.join(FORMATOS)})")
    try:
        if p.suffix == ".parquet":
            df = pd.read_parquet(p)
        elif p.suffix == ".json":
            df = pd.read_json(p, orient="records")
        else:
            df = pd.read_csv(p)
        if "fecha_hora" in df.columns:
            df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
        return df
    except (ValueError, OSError) as error:
        raise ErrorDatos(f"No se pudo leer {ruta}: {error}") from error
    finally:
        registro.debug("Lectura terminada: %s", ruta)


def guardar(df: pd.DataFrame, ruta: str) -> None:
    """Guarda las operaciones en un archivo; crea la carpeta si no existe.

    Parámetros:
        df: tabla a guardar.
        ruta: destino (.csv, .json o .parquet).

    Lanza:
        ErrorDatos: si el formato no se soporta o no se puede escribir.
    """
    p = Path(ruta)
    if p.suffix not in FORMATOS:
        raise ErrorDatos(f"Formato no soportado: {p.suffix} (use {', '.join(FORMATOS)})")
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".parquet":
            df.to_parquet(p, index=False)
        elif p.suffix == ".json":
            df.to_json(p, orient="records", date_format="iso", force_ascii=False, indent=1)
        else:
            df.to_csv(p, index=False)
    except (ValueError, OSError) as error:
        raise ErrorDatos(f"No se pudo guardar {ruta}: {error}") from error
    finally:
        registro.debug("Escritura terminada: %s", ruta)
