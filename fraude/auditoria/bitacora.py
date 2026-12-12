"""Bitácora de auditoría con cadena de hashes (RF08).

Cada registro guarda el hash del anterior. Si alguien modifica o borra una línea,
la cadena deja de coincidir y ``verificar`` lo detecta.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path


class Bitacora:
    """Registro de eventos de solo agregar: no se edita ni se borra.

    Se guarda en un archivo JSONL (un registro JSON por línea).
    """

    def __init__(self, ruta: str = "data/bitacora.jsonl") -> None:
        """Parámetros:
            ruta: archivo de la bitácora; se crea (junto con su carpeta) si no existe.
        """
        self.ruta = Path(ruta)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.ruta.touch(exist_ok=True)

    @staticmethod
    def _hash(registro: dict) -> str:
        """Calcula la huella SHA-256 de un registro (cualquier cambio en él cambia la huella)."""
        contenido = json.dumps(registro, sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha256(contenido.encode("utf-8")).hexdigest()

    def leer(self) -> list:
        """Devuelve todos los registros como lista de diccionarios."""
        lineas = self.ruta.read_text(encoding="utf-8").splitlines()
        return [json.loads(linea) for linea in lineas if linea.strip()]

    def registrar(self, evento: str, id_alerta: str, usuario: str, detalle: dict = None) -> dict:
        """Agrega un registro enlazado con el anterior.

        Parámetros:
            evento: qué ocurrió ('creada', 'cambio_estado', ...).
            id_alerta: alerta involucrada.
            usuario: quién lo hizo.
            detalle: datos adicionales.

        Devuelve:
            El registro escrito, con su número, fecha, hash anterior y hash propio.
        """
        previos = self.leer()
        registro = {
            "n": len(previos) + 1,
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "evento": evento,
            "id_alerta": id_alerta,
            "usuario": usuario,
            "detalle": detalle or {},
            "hash_anterior": previos[-1]["hash"] if previos else "0" * 64,
        }
        registro["hash"] = self._hash(registro)
        with self.ruta.open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(registro, ensure_ascii=False, default=str) + "\n")
        return registro

    def verificar(self) -> bool:
        """Comprueba que ningún registro fue alterado ni eliminado.

        Devuelve:
            True si la cadena de hashes es íntegra; False si algún registro no coincide.
        """
        anterior = "0" * 64
        for registro in self.leer():
            sin_hash = {k: v for k, v in registro.items() if k != "hash"}
            if registro["hash_anterior"] != anterior or self._hash(sin_hash) != registro["hash"]:
                return False
            anterior = registro["hash"]
        return True
