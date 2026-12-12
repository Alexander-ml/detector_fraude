"""Prueba del ciclo de vida de una alerta: estados permitidos y aviso a los observadores."""
import pandas as pd
import pytest

from fraude.alertas.gestor import GestorAlertas
from fraude.alertas.observadores import ObservadorBitacora, ObservadorExportacion
from fraude.auditoria.bitacora import Bitacora
from fraude.excepciones import TransicionInvalidaError
from fraude.modelos.alerta import EstadoAlerta


def test_alerta_sigue_el_flujo_de_estados_y_avisa_a_sus_observadores(tmp_path):
    bitacora = Bitacora(str(tmp_path / "bitacora.jsonl"))
    gestor = GestorAlertas()
    gestor.suscribir(ObservadorBitacora(bitacora))
    gestor.suscribir(ObservadorExportacion(str(tmp_path / "cerrados.csv")))
    sospechosa = pd.DataFrame({"id_operacion": ["OP1"], "puntaje": [60], "nivel": ["medio"],
                               "R05": [True], "peso_R05": [30]})
    alerta = gestor.crear_alertas(sospechosa, ["R05"])[0]

    gestor.cambiar_estado(alerta.id_alerta, EstadoAlerta.EN_REVISION, "ana")
    gestor.cambiar_estado(alerta.id_alerta, EstadoAlerta.FRAUDE_CONFIRMADO, "ana", "el cliente no la reconoce")

    assert len(bitacora.leer()) == 3                       # creada + dos cambios de estado
    assert (tmp_path / "cerrados.csv").exists()             # al cerrarse, se exportó
    with pytest.raises(TransicionInvalidaError):            # un caso cerrado no se vuelve a abrir
        gestor.cambiar_estado(alerta.id_alerta, EstadoAlerta.EN_REVISION, "ana")
