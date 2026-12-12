"""Reglas R05 y R06, aplicadas a transferencias.

Igual que las de tarjetas: reciben el DataFrame con las variables ya calculadas
y devuelven una serie booleana.
"""
import pandas as pd

from fraude.reglas.base import Regla


class ReglaBeneficiarioNuevo(Regla):
    """R05: transferencia a un beneficiario nuevo con un monto muy superior al promedio del cliente."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True en transferencias a beneficiario nuevo cuyo monto supera ``multiplo_promedio`` (3) veces el promedio."""
        multiplo = self.parametros.get("multiplo_promedio", 3)
        return ((df["tipo_operacion"] == "transferencia")
                & df["beneficiario_nuevo"]
                & (df["monto"] > multiplo * df["media_cliente"]))


class ReglaDispositivoNuevo(Regla):
    """R06: transferencia hecha desde un dispositivo que apareció hace pocas horas."""

    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """True en transferencias desde un dispositivo nuevo con menos de ``horas`` (24) de antigüedad."""
        horas = self.parametros.get("horas", 24)
        return ((df["tipo_operacion"] == "transferencia")
                & df["dispositivo_nuevo"]
                & (df["edad_dispositivo_h"] < horas))
