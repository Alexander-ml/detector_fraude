"""Prueba de la Ley de Benford sobre los montos (RF11).

En muchos conjuntos de montos reales el primer dígito es 1 cerca del 30 % de las
veces y 9 menos del 5 %. Los montos inventados suelen alejarse de esa distribución.
"""
import numpy as np
import pandas as pd

CRITICO_CHI2_5 = 15.507  # valor crítico de chi-cuadrado, 8 grados de libertad, nivel 5 %


def primer_digito(montos: pd.Series) -> pd.Series:
    """Obtiene el primer dígito significativo de cada monto positivo (de 1 a 9)."""
    x = montos[montos > 0].astype(float)
    return (x / 10 ** np.floor(np.log10(x))).astype(int).clip(1, 9)


def analizar(montos: pd.Series) -> dict:
    """Compara la frecuencia real de primeros dígitos con la que predice Benford.

    Parámetros:
        montos: serie de montos.

    Devuelve:
        Diccionario con:
            tabla: dígito, frecuencia observada y esperada.
            n: cantidad de montos analizados.
            chi2: estadístico chi-cuadrado (mayor = más diferencia).
            mad: desviación absoluta media (distancia promedio entre ambas distribuciones).
            conformidad: 'conforme', 'aceptable', 'marginal' o 'no conforme' (según MAD).
            rechaza_h0: True si chi2 supera el valor crítico al 5 %.
    """
    digitos_montos = primer_digito(montos)
    n = len(digitos_montos)
    digitos = np.arange(1, 10)
    esperado = np.log10(1 + 1 / digitos)
    observado = digitos_montos.value_counts().reindex(digitos, fill_value=0).to_numpy() / max(n, 1)
    chi2 = float((n * (observado - esperado) ** 2 / esperado).sum())
    mad = float(np.abs(observado - esperado).mean())
    if mad < 0.006:
        conformidad = "conforme"
    elif mad < 0.012:
        conformidad = "aceptable"
    elif mad < 0.015:
        conformidad = "marginal"
    else:
        conformidad = "no conforme"
    return {
        "tabla": pd.DataFrame({"digito": digitos, "observado": observado, "esperado": esperado}),
        "n": n, "chi2": chi2, "mad": mad, "conformidad": conformidad,
        "rechaza_h0": chi2 > CRITICO_CHI2_5,
    }
