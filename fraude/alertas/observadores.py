"""Observadores de alertas (patrón Observer).

Un observador es cualquier objeto que quiere enterarse de lo que pasa con las alertas.
El gestor los avisa a todos sin conocerlos, así que agregar un destino nuevo (por ejemplo
un correo) es crear una clase hija de ``Observador`` y suscribirla, sin tocar el gestor.
"""
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from fraude.modelos.alerta import Alerta


class Observador(ABC):
    """Clase base: quien quiera enterarse de las alertas hereda de ella."""

    @abstractmethod
    def actualizar(self, alerta: Alerta, evento: str) -> None:
        """Recibe el aviso del gestor.

        Parámetros:
            alerta: la alerta afectada.
            evento: qué pasó ('creada' o 'cambio_estado').
        """


class ObservadorBitacora(Observador):
    """Registra cada evento de alerta en la bitácora de auditoría."""

    def __init__(self, bitacora) -> None:
        """Parámetros:
            bitacora: objeto ``Bitacora`` donde se escribe.
        """
        self.bitacora = bitacora

    def actualizar(self, alerta: Alerta, evento: str) -> None:
        """Escribe en la bitácora el evento, la alerta, quién lo hizo, su estado actual y el motivo."""
        self.bitacora.registrar(
            evento=evento, id_alerta=alerta.id_alerta, usuario=alerta.analista or "sistema",
            detalle={"operacion": alerta.id_operacion, "estado": alerta.estado.value,
                     "puntaje": alerta.puntaje, "nivel": alerta.nivel, "motivo": alerta.motivo},
        )


class ObservadorInterfaz(Observador):
    """Guarda los últimos eventos para mostrarlos en pantalla."""

    def __init__(self, maximo: int = 50) -> None:
        """Parámetros:
            maximo: cuántos eventos recientes se conservan.
        """
        self.eventos: list = []
        self.maximo = maximo

    def actualizar(self, alerta: Alerta, evento: str) -> None:
        """Agrega el evento a la lista y descarta los más antiguos si se excede el máximo."""
        self.eventos.append(f"{evento}: alerta {alerta.id_alerta} ({alerta.nivel}, {alerta.puntaje})")
        del self.eventos[:-self.maximo]


class ObservadorExportacion(Observador):
    """Cuando una alerta se cierra, la agrega a un archivo CSV de casos cerrados (RF12)."""

    CERRADOS = {"falso_positivo", "fraude_confirmado"}

    def __init__(self, ruta: str) -> None:
        """Parámetros:
            ruta: archivo CSV de destino; se crea si no existe.
        """
        self.ruta = Path(ruta)

    def actualizar(self, alerta: Alerta, evento: str) -> None:
        """Si la alerta quedó cerrada, agrega una fila al CSV; si no, no hace nada."""
        if alerta.estado.value not in self.CERRADOS:
            return
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        fila = pd.DataFrame([{
            "id_alerta": alerta.id_alerta, "id_operacion": alerta.id_operacion,
            "estado": alerta.estado.value, "analista": alerta.analista,
            "fecha_cierre": alerta.fecha_cierre, "puntaje": alerta.puntaje,
        }])
        fila.to_csv(self.ruta, mode="a", header=not self.ruta.exists(), index=False)
