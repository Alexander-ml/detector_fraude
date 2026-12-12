"""Validación de los datos contra ``config/esquema.json`` (RF02).

Rechaza archivos con columnas obligatorias ausentes, valores vacíos, montos
negativos o valores fuera de las listas permitidas, y deja los tipos listos.
"""
import json
from pathlib import Path

import pandas as pd

from fraude.excepciones import ColumnasFaltantesError, ErrorDatos

RUTA_ESQUEMA = "config/esquema.json"


def cargar_esquema(ruta: str = RUTA_ESQUEMA) -> dict:
    """Lee el esquema de la tabla ``operaciones`` desde el JSON.

    Parámetros:
        ruta: ubicación del archivo de esquema.

    Devuelve:
        Diccionario con las claves ``columnas`` y ``valores_permitidos``.
    """
    return json.loads(Path(ruta).read_text(encoding="utf-8"))["operaciones"]


def validar(df: pd.DataFrame, ruta_esquema: str = RUTA_ESQUEMA) -> pd.DataFrame:
    """Valida las operaciones y devuelve una copia con los tipos correctos.

    Parámetros:
        df: tabla de operaciones a validar.
        ruta_esquema: ubicación del archivo de esquema.

    Devuelve:
        Copia del DataFrame con ``fecha_hora`` como fecha, ``monto`` numérico y
        ``es_fraude`` como entero pequeño; las columnas opcionales ausentes se crean vacías.

    Lanza:
        ColumnasFaltantesError: si falta una columna obligatoria.
        ErrorDatos: si una columna obligatoria tiene vacíos, hay montos negativos
            o aparecen valores no permitidos.
    """
    esquema = cargar_esquema(ruta_esquema)
    columnas = esquema["columnas"]
    faltantes = [c for c, d in columnas.items() if d["obligatoria"] and c not in df.columns]
    if faltantes:
        raise ColumnasFaltantesError(f"Faltan columnas obligatorias: {faltantes}")
    df = df.copy()
    for col, datos in columnas.items():
        if col not in df.columns:
            df[col] = None  # columna opcional ausente: se crea vacía
        elif datos["obligatoria"] and df[col].isna().any():
            raise ErrorDatos(f"La columna obligatoria '{col}' tiene valores vacíos")
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
    df["monto"] = pd.to_numeric(df["monto"], errors="raise")
    if (df["monto"] < 0).any():
        raise ErrorDatos("Hay montos negativos")
    for col, permitidos in esquema["valores_permitidos"].items():
        invalidos = set(df[col].dropna().unique()) - set(permitidos)
        if invalidos:
            raise ErrorDatos(f"Valores no permitidos en '{col}': {sorted(invalidos)}")
    df["es_fraude"] = df["es_fraude"].astype("int8")
    return df
