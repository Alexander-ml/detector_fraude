"""Prueba del recorrido completo: datos, reglas, puntaje, alertas y bitácora."""
from fraude.datos import cargador
from fraude.flujo import ejecutar


def test_flujo_completo_detecta_fraude_con_buena_precision(tmp_path):
    df = cargador.leer("ejemplos/operaciones_ejemplo.csv")
    resultado = ejecutar(df, ruta_bitacora=str(tmp_path / "bitacora.jsonl"),
                         ruta_cerrados=str(tmp_path / "cerrados.csv"))
    assert resultado.metricas["precision"] > 0.8
    assert len(resultado.gestor.alertas) > 0
    assert resultado.bitacora.verificar()
