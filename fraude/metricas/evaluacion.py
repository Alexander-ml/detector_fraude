"""Métricas de calidad del detector (RF10).

Comparan lo que el sistema marcó como sospechoso con la verdad conocida (columna ``es_fraude``).
Solo tienen sentido con datos donde se sabe qué operaciones son fraude, como los sintéticos.
"""
import pandas as pd


def metricas(real: pd.Series, predicho: pd.Series) -> dict:
    """Calcula la matriz de confusión, la precisión, el recall y el F1.

    Parámetros:
        real: serie con 1/True donde la operación es fraude de verdad.
        predicho: serie con 1/True donde el sistema marcó fraude.

    Devuelve:
        Diccionario con:
            vp: fraudes detectados (verdaderos positivos).
            fp: falsas alarmas (falsos positivos).
            fn: fraudes no detectados (falsos negativos).
            vn: operaciones normales no marcadas (verdaderos negativos).
            precision: de lo marcado, qué parte era fraude.
            recall: de los fraudes, qué parte se detectó.
            f1: promedio armónico de precisión y recall.
    """
    real, predicho = real.astype(bool), predicho.astype(bool)
    vp = int((real & predicho).sum())
    fp = int((~real & predicho).sum())
    fn = int((real & ~predicho).sum())
    vn = int((~real & ~predicho).sum())
    precision = vp / (vp + fp) if vp + fp else 0.0
    recall = vp / (vp + fn) if vp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"vp": vp, "fp": fp, "fn": fn, "vn": vn,
            "precision": precision, "recall": recall, "f1": f1}


def evaluar(resultado: pd.DataFrame, umbral: int = 40) -> dict:
    """Evalúa el detector tratando como "marcada" toda operación con puntaje >= umbral.

    Parámetros:
        resultado: salida del motor (con ``es_fraude`` y ``puntaje``).
        umbral: puntaje mínimo para considerar una operación sospechosa.
    """
    return metricas(resultado["es_fraude"], resultado["puntaje"] >= umbral)


def por_tipo_fraude(resultado: pd.DataFrame, umbral: int = 40) -> pd.DataFrame:
    """Cuenta cuántas operaciones fraudulentas de cada tipo fueron detectadas.

    Devuelve:
        Una fila por tipo de fraude con ``total``, ``detectadas`` y ``recall``.
    """
    fraudes = resultado[resultado["es_fraude"] == 1]
    grupo = fraudes.assign(detectada=fraudes["puntaje"] >= umbral).groupby("tipo_fraude")["detectada"]
    return pd.DataFrame({"total": grupo.size(), "detectadas": grupo.sum().astype(int),
                         "recall": grupo.mean()}).reset_index()
