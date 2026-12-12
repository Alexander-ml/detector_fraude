"""Variables derivadas de las operaciones (RF03), calculadas de forma vectorizada.

Cada columna nueva la usa una regla. Se calculan una sola vez y todas las reglas las
comparten. No hay bucles fila por fila: todo se hace con operaciones de Pandas y NumPy.

Columnas que agrega ``calcular_variables``:
    media_cliente, z_monto      -> R01 (monto atípico)
    ops_ventana                 -> R02 (velocidad)
    velocidad_kmh               -> R03 (viaje imposible)
    ops_pequenas                -> R04 (prueba de tarjeta)
    beneficiario_nuevo          -> R05 (beneficiario nuevo con monto alto)
    edad_dispositivo_h,
    dispositivo_nuevo           -> R06 (dispositivo nuevo y transferencia)
"""
import numpy as np
import pandas as pd

RADIO_TIERRA_KM = 6371.0
HISTORIAL_MINIMO = 10  # operaciones previas que un cliente necesita para que R01 lo evalúe


def haversine(lat1, lon1, lat2, lon2):
    """Calcula la distancia en kilómetros entre dos puntos de la Tierra.

    Funciona con números sueltos o con columnas completas (NumPy opera sobre todas a la vez).

    Parámetros:
        lat1, lon1: coordenadas del primer punto, en grados.
        lat2, lon2: coordenadas del segundo punto, en grados.

    Devuelve:
        Distancia en km sobre la superficie terrestre.
    """
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


def _conteo_ventana(df: pd.DataFrame, clave: str, ventana: str, filtro=None) -> pd.Series:
    """Cuenta, para cada operación, cuántas del mismo grupo ocurrieron en la ventana de tiempo previa.

    La operación misma se incluye en la cuenta.

    Parámetros:
        df: operaciones ordenadas por fecha.
        clave: columna que define el grupo (por ejemplo ``id_tarjeta``).
        ventana: duración en formato Pandas ('1h', '10min').
        filtro: serie booleana; si se da, solo se cuentan las operaciones donde es True.

    Devuelve:
        Serie alineada con ``df`` (0 donde la operación quedó fuera del filtro).
    """
    base = df if filtro is None else df[filtro]
    conteo = base.set_index("fecha_hora").assign(_u=1).groupby(clave)["_u"].rolling(ventana).sum()
    conteo = conteo.reset_index(level=0, drop=True)
    resultado = pd.Series(0.0, index=df.index)
    # rolling devuelve los grupos uno tras otro; se vuelve a poner cada valor en su fila original.
    orden = base.sort_values([clave, "fecha_hora"], kind="stable").index
    resultado.loc[orden] = conteo.to_numpy()
    return resultado


def calcular_variables(df: pd.DataFrame, ventana_velocidad: str = "1h",
                       ventana_prueba: str = "10min", monto_pequeno: float = 5) -> pd.DataFrame:
    """Agrega a las operaciones las columnas que necesitan las reglas.

    Parámetros:
        df: operaciones ya validadas.
        ventana_velocidad: ventana para contar operaciones por tarjeta (R02).
        ventana_prueba: ventana para contar compras pequeñas (R04).
        monto_pequeno: monto máximo, en soles, para considerar una compra "pequeña" (R04).

    Devuelve:
        Copia del DataFrame ordenada por fecha, con las columnas nuevas.
    """
    df = df.sort_values("fecha_hora", kind="stable").copy()

    # R01: ¿cuántas desviaciones se aleja el monto del promedio histórico del cliente?
    # Solo se usa el pasado: promedio y desviación se calculan con las operaciones anteriores.
    g = df.groupby("id_cliente")["monto"]
    previas = g.cumcount()  # operaciones anteriores del cliente
    suma = g.cumsum() - df["monto"]  # suma de montos anteriores
    suma2 = (df["monto"] ** 2).groupby(df["id_cliente"]).cumsum() - df["monto"] ** 2
    media = suma / previas.replace(0, np.nan)
    varianza = (suma2 / previas.replace(0, np.nan)) - media ** 2
    desviacion = np.sqrt(varianza.clip(lower=0))
    df["media_cliente"] = media
    df["z_monto"] = ((df["monto"] - media) / desviacion.replace(0, np.nan)).fillna(0)
    df.loc[previas < HISTORIAL_MINIMO, "z_monto"] = 0   # sin historial suficiente no se juzga

    # R02: cantidad de operaciones de la misma tarjeta dentro de la ventana
    tarjeta = df["id_tarjeta"].notna()
    df["ops_ventana"] = _conteo_ventana(df, "id_tarjeta", ventana_velocidad, tarjeta)

    # R03: velocidad necesaria para ir de la operación anterior de la tarjeta a esta
    t = df[tarjeta].sort_values(["id_tarjeta", "fecha_hora"], kind="stable")
    anterior = t.groupby("id_tarjeta")[["latitud", "longitud", "fecha_hora"]].shift()
    km = haversine(anterior["latitud"], anterior["longitud"], t["latitud"], t["longitud"])
    horas = (t["fecha_hora"] - anterior["fecha_hora"]).dt.total_seconds() / 3600
    df["velocidad_kmh"] = 0.0
    # clip evita dividir entre casi cero cuando dos operaciones son casi simultáneas.
    df.loc[t.index, "velocidad_kmh"] = (km / horas.clip(lower=1 / 60)).fillna(0)

    # R04: compras pequeñas de la misma tarjeta dentro de una ventana corta
    pequena = tarjeta & (df["monto"] <= monto_pequeno)
    df["ops_pequenas"] = _conteo_ventana(df, "id_tarjeta", ventana_prueba, pequena)
    df.loc[~pequena, "ops_pequenas"] = 0

    # R05: beneficiario que el cliente usa por primera vez
    es_transferencia = df["tipo_operacion"] == "transferencia"
    df["beneficiario_nuevo"] = False
    transferencias = df[es_transferencia & df["id_beneficiario"].notna()]
    df.loc[transferencias.index, "beneficiario_nuevo"] = ~transferencias.duplicated(["id_cliente", "id_beneficiario"])
    # La primera transferencia de un cliente forma su historial: no se marca como "nueva".
    primera = df[es_transferencia].groupby("id_cliente").cumcount() == 0
    df.loc[primera[primera].index, "beneficiario_nuevo"] = False

    # R06: dispositivo distinto del primero que usó el cliente, y hace cuánto apareció
    primera_vez = df.groupby(["id_cliente", "id_dispositivo"])["fecha_hora"].transform("min")
    df["edad_dispositivo_h"] = (df["fecha_hora"] - primera_vez).dt.total_seconds() / 3600
    primer_dispositivo = df.groupby("id_cliente")["id_dispositivo"].transform("first")
    df["dispositivo_nuevo"] = df["id_dispositivo"] != primer_dispositivo
    return df
