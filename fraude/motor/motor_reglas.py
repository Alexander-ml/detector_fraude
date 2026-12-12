"""Motor que aplica todas las reglas y entrega el puntaje por operación (RF04, RF06)."""
import json
from pathlib import Path

import pandas as pd

from fraude.excepciones import ConfiguracionInvalidaError
from fraude.motor.puntaje import calcular_puntaje, clasificar_nivel
from fraude.reglas.fabrica import FabricaReglas
from fraude.variables.calculo import calcular_variables


class MotorReglas:
    """Aplica una lista de reglas a las operaciones.

    Agregación: el motor *tiene* reglas, pero no sabe cuáles son ni cuántas; las reglas
    existen por separado y se le entregan al crearlo.
    """

    def __init__(self, reglas: list, niveles: dict = None):
        """Crea el motor.

        Parámetros:
            reglas: lista de objetos ``Regla``.
            niveles: puntajes mínimos del nivel medio y alto, por ejemplo ``{"medio": 40, "alto": 70}``.
        """
        self.reglas: list = reglas
        self.niveles = niveles or {"medio": 40, "alto": 70}

    @classmethod
    def desde_config(cls, ruta: str = "config/reglas.json") -> "MotorReglas":
        """Crea el motor leyendo las reglas y los niveles de ``reglas.json``.

        Parámetros:
            ruta: ubicación del archivo de reglas.

        Lanza:
            ConfiguracionInvalidaError: si el archivo no existe o es inválido.
        """
        try:
            niveles = json.loads(Path(ruta).read_text(encoding="utf-8")).get("niveles")
        except (OSError, json.JSONDecodeError) as error:
            raise ConfiguracionInvalidaError(f"Configuración inválida: {error}") from error
        return cls(FabricaReglas.desde_archivo(ruta), niveles)

    def _parametro(self, codigo: str, nombre: str, defecto):
        """Busca un parámetro de una regla concreta; si esa regla no está activa, devuelve ``defecto``."""
        for regla in self.reglas:
            if regla.codigo == codigo:
                return regla.parametros.get(nombre, defecto)
        return defecto

    @property
    def codigos(self) -> list:
        """Códigos de las reglas activas, en orden."""
        return [r.codigo for r in self.reglas]

    def evaluar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Evalúa todas las operaciones.

        Calcula las variables, aplica cada regla, suma los pesos y clasifica el nivel.

        Parámetros:
            df: operaciones validadas.

        Devuelve:
            DataFrame con las variables derivadas más, por regla, una columna booleana (``R01``...)
            y una columna ``peso_R01``..., y al final ``puntaje`` (0-100) y ``nivel`` ('bajo', 'medio', 'alto').
        """
        df = calcular_variables(
            df,
            ventana_velocidad=self._parametro("R02", "ventana", "1h"),
            ventana_prueba=self._parametro("R04", "ventana", "10min"),
            monto_pequeno=self._parametro("R04", "monto_pequeno", 5),
        )
        for regla in self.reglas:
            df[regla.codigo] = regla.evaluar(df).fillna(False).astype(bool)
            df[f"peso_{regla.codigo}"] = regla.peso
        df["puntaje"] = calcular_puntaje(df, {r.codigo: r.peso for r in self.reglas})
        df["nivel"] = clasificar_nivel(df["puntaje"], **self.niveles)
        return df
