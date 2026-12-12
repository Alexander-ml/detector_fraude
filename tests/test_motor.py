"""Prueba del puntaje de riesgo."""
import pandas as pd

from fraude.motor.puntaje import calcular_puntaje


def test_puntaje_suma_los_pesos_y_no_pasa_de_100():
    matriz = pd.DataFrame({"R01": [True, False], "R02": [True, True], "R03": [True, False], "R05": [True, False]})
    pesos = {"R01": 30, "R02": 40, "R03": 35, "R05": 30}
    # Primera fila: 30 + 40 + 35 + 30 = 135, que se recorta a 100. Segunda fila: solo R02 = 40.
    assert calcular_puntaje(matriz, pesos).tolist() == [100, 40]
