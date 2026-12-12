"""Alerta y sus estados: contrato compartido por alertas, auditoría e interfaz."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class EstadoAlerta(Enum):
    """Estados posibles de una alerta, desde su creación hasta su cierre."""

    NUEVA = "nueva"
    EN_REVISION = "en_revision"
    ESCALADA = "escalada"
    FALSO_POSITIVO = "falso_positivo"
    FRAUDE_CONFIRMADO = "fraude_confirmado"


@dataclass(frozen=True)
class DetalleRegla:
    """Una regla cumplida por una operación y los puntos que aportó (explica por qué saltó la alerta)."""

    codigo: str
    puntos: int


@dataclass
class Alerta:
    """Alerta generada para una operación de nivel medio o alto.

    Composición: las reglas cumplidas (``DetalleRegla``) pertenecen a la alerta y no existen sin ella.

    Atributos:
        id_alerta: identificador de la alerta.
        id_operacion: operación que la originó.
        fecha_creacion: cuándo se creó.
        puntaje: puntaje de riesgo de 0 a 100.
        nivel: 'medio' o 'alto'.
        reglas_cumplidas: lista de ``DetalleRegla``.
        estado: estado actual; empieza en ``NUEVA``.
        analista: quién hizo el último cambio de estado.
        motivo: por qué se hizo el último cambio de estado.
        fecha_cierre: cuándo se cerró (solo si fue falso positivo o fraude confirmado).
    """

    id_alerta: str
    id_operacion: str
    fecha_creacion: datetime
    puntaje: int
    nivel: str
    reglas_cumplidas: list = field(default_factory=list)
    estado: EstadoAlerta = EstadoAlerta.NUEVA
    analista: Optional[str] = None
    motivo: Optional[str] = None
    fecha_cierre: Optional[datetime] = None
