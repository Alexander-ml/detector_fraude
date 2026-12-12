"""Punto de entrada del detector de fraude: abre la interfaz en el navegador.

Ejecutar desde la raíz del proyecto:
    python main.py
"""
import subprocess
import sys


def main() -> None:
    """Lanza la aplicación Streamlit."""
    subprocess.run([sys.executable, "-m", "streamlit", "run", "fraude/interfaz/app.py"])


if __name__ == "__main__":
    main()
