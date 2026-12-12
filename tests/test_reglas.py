"""Prueba de una regla de detección con una tabla mínima de resultado conocido."""
import pandas as pd

from fraude.reglas.transferencias import ReglaBeneficiarioNuevo


def test_beneficiario_nuevo_solo_marca_transferencias_con_monto_alto():
    df = pd.DataFrame({
        "tipo_operacion": ["transferencia", "transferencia", "transferencia", "compra"],
        "beneficiario_nuevo": [True, True, False, True],
        "monto": [400.0, 100.0, 400.0, 400.0],
        "media_cliente": [100.0, 100.0, 100.0, 100.0],
    })
    regla = ReglaBeneficiarioNuevo(codigo="R05", nombre="R05", peso=30, multiplo_promedio=3)
    # Solo la 1ª cumple todo: transferencia, beneficiario nuevo y monto mayor a 3 veces el promedio.
    assert regla.evaluar(df).tolist() == [True, False, False, False]
