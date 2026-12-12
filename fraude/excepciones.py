"""Excepciones propias del sistema.

Jerarquía (cada clase "es un" tipo de la que hereda):

    Exception
    └── ErrorFraude
        ├── ErrorDatos
        │   └── ColumnasFaltantesError
        ├── ReglaDesconocidaError
        ├── ConfiguracionInvalidaError
        └── TransicionInvalidaError

Atrapar ``ErrorFraude`` captura cualquier error del sistema; atrapar ``ErrorDatos``
captura solo los problemas con los datos.
"""


class ErrorFraude(Exception):
    """Base de todas las excepciones del sistema."""


class ErrorDatos(ErrorFraude):
    """Problema al leer, validar o escribir datos."""


class ColumnasFaltantesError(ErrorDatos):
    """El archivo no trae todas las columnas obligatorias."""


class ReglaDesconocidaError(ErrorFraude):
    """La configuración pide una regla que no existe."""


class ConfiguracionInvalidaError(ErrorFraude):
    """El archivo de configuración tiene un formato o valores inválidos."""


class TransicionInvalidaError(ErrorFraude):
    """Se intentó un cambio de estado de una alerta que el flujo no permite."""
