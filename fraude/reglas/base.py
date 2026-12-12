"""Clase base de las reglas de detección (patrón Strategy).

Cada regla es una "estrategia" intercambiable: todas se usan igual (``evaluar``) pero
cada una decide a su manera qué operaciones son sospechosas. Agregar una regla nueva
es crear una clase hija, sin tocar el motor.
"""
from abc import ABC, abstractmethod

import pandas as pd


class Regla(ABC):
    """Una regla marca operaciones atípicas y aporta puntos según su peso.

    Es una clase abstracta: no se usa directamente, solo a través de sus clases hijas.

    Atributos:
        codigo: identificador corto (R01 a R06).
        nombre: nombre legible para pantallas e informes.
        peso: puntos que suma cuando la regla se cumple.
        activa: si es False, la fábrica no la crea.
        parametros: umbrales propios de la regla (vienen de ``config/reglas.json``).
    """

    def __init__(self, codigo: str, nombre: str, peso: int, activa: bool = True, **parametros):
        """Guarda los datos comunes de toda regla.

        Parámetros:
            codigo: identificador de la regla.
            nombre: nombre legible.
            peso: puntos que aporta.
            activa: si la regla está encendida.
            **parametros: umbrales específicos, por ejemplo ``desviaciones=3``.
        """
        self.codigo = codigo
        self.nombre = nombre
        self.peso = peso
        self.activa = activa
        self.parametros = parametros

    @abstractmethod
    def evaluar(self, df: pd.DataFrame) -> pd.Series:
        """Decide qué operaciones cumplen la regla.

        Parámetros:
            df: operaciones con las variables ya calculadas (ver ``variables/calculo.py``).

        Devuelve:
            Serie booleana alineada con ``df``: True donde la operación cumple la regla.
        """
