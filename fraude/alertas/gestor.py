"""GestorAlertas: crea alertas, controla su estado y avisa a los observadores (RF07, RF08).

Es el *sujeto* del patrón Observer: mantiene una lista de observadores y los avisa
cada vez que una alerta se crea o cambia.
"""
from datetime import datetime

import pandas as pd

from fraude.alertas.observadores import Observador
from fraude.excepciones import TransicionInvalidaError
from fraude.modelos.alerta import Alerta, DetalleRegla, EstadoAlerta

E = EstadoAlerta
# Estado actual -> estados a los que se puede pasar. Los estados finales no tienen salida.
TRANSICIONES = {
    E.NUEVA: {E.EN_REVISION},
    E.EN_REVISION: {E.ESCALADA, E.FALSO_POSITIVO, E.FRAUDE_CONFIRMADO},
    E.ESCALADA: {E.FALSO_POSITIVO, E.FRAUDE_CONFIRMADO},
    E.FALSO_POSITIVO: set(),
    E.FRAUDE_CONFIRMADO: set(),
}


class GestorAlertas:
    """Sujeto que avisa a sus observadores sin saber quiénes son (agregación)."""

    def __init__(self) -> None:
        """Crea el gestor sin observadores ni alertas."""
        self._observadores: list = []
        self.alertas: dict = {}  # id_alerta -> Alerta

    def suscribir(self, observador: Observador) -> None:
        """Agrega un observador; desde ahora recibirá todos los avisos."""
        self._observadores.append(observador)

    def notificar(self, alerta: Alerta, evento: str) -> None:
        """Avisa a todos los observadores suscritos.

        Parámetros:
            alerta: la alerta afectada.
            evento: 'creada' o 'cambio_estado'.
        """
        for observador in self._observadores:
            observador.actualizar(alerta, evento)

    def crear_alertas(self, resultado: pd.DataFrame, codigos: list) -> list:
        """Crea una alerta por cada operación de nivel medio o alto y avisa a los observadores.

        Parámetros:
            resultado: salida del motor (con ``puntaje``, ``nivel``, una columna por regla y ``peso_<regla>``).
            codigos: códigos de las reglas activas, por ejemplo ``["R01", ..., "R06"]``.

        Devuelve:
            Lista de las alertas nuevas.
        """
        nuevas = []
        sospechosas = resultado[resultado["nivel"] != "bajo"]
        for i, (_, fila) in enumerate(sospechosas.iterrows(), start=len(self.alertas) + 1):
            detalle = [DetalleRegla(c, int(fila[f"peso_{c}"])) for c in codigos if fila[c]]
            alerta = Alerta(f"AL{i:05d}", fila["id_operacion"], datetime.now(),
                            int(fila["puntaje"]), fila["nivel"], detalle)
            self.alertas[alerta.id_alerta] = alerta
            nuevas.append(alerta)
            self.notificar(alerta, "creada")
        return nuevas

    def cambiar_estado(self, id_alerta: str, estado: EstadoAlerta, analista: str, motivo: str = "") -> Alerta:
        """Cambia el estado de una alerta respetando el flujo y avisa a los observadores.

        Parámetros:
            id_alerta: alerta a modificar.
            estado: nuevo estado.
            analista: quién hace el cambio (queda en la bitácora).
            motivo: por qué se hace el cambio (queda en la bitácora).

        Devuelve:
            La alerta actualizada.

        Lanza:
            TransicionInvalidaError: si el flujo no permite pasar del estado actual al nuevo.
        """
        alerta = self.alertas[id_alerta]
        if estado not in TRANSICIONES[alerta.estado]:
            raise TransicionInvalidaError(f"No se puede pasar de {alerta.estado.value} a {estado.value}")
        alerta.estado = estado
        alerta.analista = analista
        alerta.motivo = motivo or None
        if not TRANSICIONES[estado]:  # sin salidas: la alerta quedó cerrada
            alerta.fecha_cierre = datetime.now()
        self.notificar(alerta, "cambio_estado")
        return alerta
