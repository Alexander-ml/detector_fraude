"""Cálculo del puntaje de riesgo y su nivel (RF06)."""
import pandas as pd


def calcular_puntaje(matriz: pd.DataFrame, pesos: dict) -> pd.Series:
    """Suma los pesos de las reglas cumplidas, con tope de 100.

    Fórmula: ``puntaje = min(100, suma de peso_i * r_i)``, donde ``r_i`` vale 1 si la regla se cumplió.

    Parámetros:
        matriz: DataFrame con una columna booleana por regla (nombre = código de la regla).
        pesos: diccionario código -> peso, por ejemplo ``{"R01": 30, "R02": 40}``.

    Devuelve:
        Serie de enteros entre 0 y 100, uno por operación.
    """
    total = sum(matriz[codigo].astype(int) * peso for codigo, peso in pesos.items())
    return total.clip(upper=100).astype(int)


def clasificar_nivel(puntaje: pd.Series, medio: int = 40, alto: int = 70) -> pd.Series:
    """Convierte el puntaje en nivel de riesgo.

    - bajo: menos de ``medio``
    - medio: desde ``medio`` hasta ``alto - 1``
    - alto: ``alto`` o más

    Parámetros:
        puntaje: serie de puntajes.
        medio: puntaje mínimo del nivel medio.
        alto: puntaje mínimo del nivel alto.

    Devuelve:
        Serie de textos 'bajo', 'medio' o 'alto'.
    """
    return pd.cut(puntaje, bins=[-1, medio - 1, alto - 1, 101],
                  labels=["bajo", "medio", "alto"]).astype(str)
