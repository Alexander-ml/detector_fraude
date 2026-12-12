"""Flujo completo del sistema: validación -> motor -> alertas -> auditoría -> métricas.

Lo usa la interfaz cuando se pulsa «Ejecutar análisis».
"""
from dataclasses import dataclass

import pandas as pd

from fraude.alertas.gestor import GestorAlertas
from fraude.alertas.observadores import ObservadorBitacora, ObservadorExportacion, ObservadorInterfaz
from fraude.auditoria import benford
from fraude.auditoria.bitacora import Bitacora
from fraude.datos.validador import validar
from fraude.metricas import evaluacion
from fraude.motor.motor_reglas import MotorReglas


@dataclass
class Resultado:
    """Todo lo que produce una ejecución del sistema.

    Atributos:
        operaciones: operaciones evaluadas (con reglas, puntaje y nivel).
        gestor: gestor con todas las alertas creadas.
        bitacora: bitácora de auditoría.
        interfaz: observador con los eventos recientes.
        motor: motor con las reglas usadas.
        metricas: precisión, recall y F1 con el umbral del nivel medio.
        benford: resultado de la prueba de Benford.
    """

    operaciones: pd.DataFrame
    gestor: GestorAlertas
    bitacora: Bitacora
    interfaz: ObservadorInterfaz
    motor: MotorReglas
    metricas: dict
    benford: dict


def ejecutar(df: pd.DataFrame, ruta_reglas: str = "config/reglas.json",
             ruta_bitacora: str = "data/bitacora.jsonl", ruta_cerrados: str = "data/casos_cerrados.csv",
             ruta_esquema: str = "config/esquema.json") -> Resultado:
    """Ejecuta todo el sistema de principio a fin.

    Parámetros:
        df: operaciones a analizar.
        ruta_reglas: archivo de reglas.
        ruta_bitacora: archivo de la bitácora de auditoría.
        ruta_cerrados: CSV donde se exportan las alertas cerradas.
        ruta_esquema: archivo de esquema para validar.

    Devuelve:
        Un ``Resultado`` con operaciones evaluadas, alertas, bitácora, métricas y Benford.
    """
    df = validar(df, ruta_esquema)
    motor = MotorReglas.desde_config(ruta_reglas)
    evaluadas = motor.evaluar(df)

    # Se suscriben los tres observadores y luego se crean las alertas: cada una los avisa.
    bitacora = Bitacora(ruta_bitacora)
    interfaz = ObservadorInterfaz()
    gestor = GestorAlertas()
    gestor.suscribir(ObservadorBitacora(bitacora))
    gestor.suscribir(interfaz)
    gestor.suscribir(ObservadorExportacion(ruta_cerrados))
    gestor.crear_alertas(evaluadas, motor.codigos)

    return Resultado(evaluadas, gestor, bitacora, interfaz, motor,
                     evaluacion.evaluar(evaluadas, motor.niveles["medio"]),
                     benford.analizar(evaluadas["monto"]))
