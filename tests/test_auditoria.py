"""Prueba de la bitácora de auditoría: detecta si alguien modifica un registro."""
import json

from fraude.auditoria.bitacora import Bitacora


def test_bitacora_detecta_un_registro_modificado(tmp_path):
    bitacora = Bitacora(str(tmp_path / "bitacora.jsonl"))
    bitacora.registrar("creada", "AL1", "sistema")
    bitacora.registrar("cambio_estado", "AL1", "ana", {"estado": "en_revision"})
    assert bitacora.verificar()

    lineas = bitacora.ruta.read_text(encoding="utf-8").splitlines()
    registro = json.loads(lineas[0])
    registro["usuario"] = "otro"                            # alguien edita el primer registro
    lineas[0] = json.dumps(registro)
    bitacora.ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    assert not bitacora.verificar()
