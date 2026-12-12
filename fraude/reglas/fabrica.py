"""Crea las reglas a partir de ``config/reglas.json`` (patrón Factory Method, RF05).

La configuración decide qué reglas existen, cuáles están activas y con qué pesos y
umbrales; el código no cambia.
"""
import json
from pathlib import Path

from fraude.excepciones import ConfiguracionInvalidaError, ReglaDesconocidaError
from fraude.reglas import tarjetas, transferencias
from fraude.reglas.base import Regla

# Nombre de clase (como aparece en el JSON).
REGISTRO = {
    clase.__name__: clase
    for clase in (
        tarjetas.ReglaMontoAtipico,
        tarjetas.ReglaVelocidad,
        tarjetas.ReglaViajeImposible,
        tarjetas.ReglaPruebaTarjeta,
        transferencias.ReglaBeneficiarioNuevo,
        transferencias.ReglaDispositivoNuevo,
    )
}


class FabricaReglas:
    """Fábrica de reglas: convierte la configuración en objetos ``Regla``."""

    @staticmethod
    def crear(config: dict) -> Regla:
        """Crea una regla desde su entrada de configuración.

        Parámetros:
            config: diccionario con ``codigo``, ``clase``, ``nombre``, ``peso``,
                ``activa`` (opcional) y ``parametros`` (opcional).

        Devuelve:
            La regla creada.

        Lanza:
            ReglaDesconocidaError: si ``clase`` no corresponde a ninguna regla existente.
        """
        nombre_clase = config.get("clase")
        if nombre_clase not in REGISTRO:
            raise ReglaDesconocidaError(f"Regla desconocida: {nombre_clase}")
        return REGISTRO[nombre_clase](
            codigo=config["codigo"],
            nombre=config["nombre"],
            peso=config["peso"],
            activa=config.get("activa", True),
            **config.get("parametros", {}),
        )

    @classmethod
    def desde_archivo(cls, ruta: str) -> list:
        """Lee el JSON y devuelve la lista de reglas activas.

        Parámetros:
            ruta: ubicación de ``reglas.json``.

        Lanza:
            ConfiguracionInvalidaError: si el archivo no existe, no es JSON válido o le faltan campos.
            ReglaDesconocidaError: si pide una regla que no existe.
        """
        try:
            datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
            return [cls.crear(r) for r in datos["reglas"] if r.get("activa", True)]
        except (OSError, KeyError, json.JSONDecodeError) as error:
            raise ConfiguracionInvalidaError(f"Configuración inválida: {error}") from error
