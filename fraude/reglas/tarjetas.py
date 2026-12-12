"""Reglas R01 a R04, aplicadas a operaciones con tarjeta.

Todas reciben un DataFrame al que ya se le calcularon las variables
(``variables/calculo.py``) y devuelven una serie booleana, sin recorrer fila por fila.
"""
import pandas as pd

from fraude.reglas.base import Regla


class ReglaMontoAtipico(Regla):
    """R01: el monto se aleja más de N desviaciones del promedio histórico del cliente."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True donde ``z_monto`` supera el parámetro ``desviaciones`` (3 por defecto)."""
        return df["z_monto"] > self.parametros.get("desviaciones", 3)


class ReglaVelocidad(Regla):
    """R02: la misma tarjeta hace demasiadas operaciones dentro de la ventana de tiempo."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True donde ``ops_ventana`` llega a ``max_operaciones`` (5 por defecto) o más."""
        return df["ops_ventana"] >= self.parametros.get("max_operaciones", 5)


class ReglaViajeImposible(Regla):
    """R03: llegar desde la operación anterior exige una velocidad que ningún avión alcanza."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True donde ``velocidad_kmh`` supera ``max_kmh`` (900 por defecto)."""
        return df["velocidad_kmh"] > self.parametros.get("max_kmh", 900)


class ReglaPruebaTarjeta(Regla):
    """R04: varias compras de monto muy pequeño seguidas, típicas al probar una tarjeta robada."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True donde ``ops_pequenas`` llega a ``min_operaciones`` (3 por defecto) o más."""
        return df["ops_pequenas"] >= self.parametros.get("min_operaciones", 3)
