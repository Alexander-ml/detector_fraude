# Detector de fraude en tarjetas y transferencias

Sistema en Python que analiza operaciones con tarjeta y transferencias, las evalúa con seis reglas
de detección, calcula un puntaje de riesgo de 0 a 100, genera alertas para las operaciones de riesgo
medio o alto y registra cada acción en una bitácora de auditoría.

Proyecto final del curso Lenguajes de Programación, Universidad Tecnológica del Perú.

## Requisitos

- Python 3.11 o superior.
- Conexión a internet la primera vez, para instalar las librerías.

Para comprobar la versión de Python, abre una terminal y escribe `python --version`
(en Linux y macOS, `python3 --version`).

## Primera vez: preparar el proyecto

Estos pasos se hacen **una sola vez** en cada computadora. Crean un entorno virtual (la carpeta
`.venv`), que es un espacio aislado donde se instalan las librerías del proyecto sin afectar al resto
del equipo. Todos los comandos se escriben dentro de la carpeta `detector_fraude`.

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si al activar aparece un error que dice que la ejecución de scripts está deshabilitada, ejecuta
una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, responde `S` y vuelve a activar.
En la terminal clásica (cmd), el comando de activación es `.venv\Scripts\activate.bat`.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Ubuntu o Debian, si el primer comando falla, instala antes el módulo de entornos virtuales con
`sudo apt install python3-venv`.

### macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Comprobar que todo funciona

```bash
pytest
```

Deben pasar las 5 pruebas. Si aparece un error como `No module named 'numpy'`, el entorno
virtual no está activado o las librerías no se instalaron.

## Cada vez que trabajes en el proyecto

Al abrir una terminal nueva, activa el entorno virtual antes de cualquier otro comando:

| Sistema | Comando |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Linux y macOS | `source .venv/bin/activate` |

Cuando el entorno está activo, la terminal muestra `(.venv)` al inicio de la línea.
En el editor (por ejemplo, VS Code), selecciona como intérprete el Python de la carpeta `.venv`.

## Cómo usarlo

### Interfaz gráfica

```bash
python main.py
```

Abre la interfaz en el navegador (normalmente `http://localhost:8501`). Es equivalente a
`streamlit run fraude/interfaz/app.py`. En la barra lateral:

1. Elige el archivo de operaciones. Aparecen los archivos CSV, JSON o Parquet de la carpeta
   `ejemplos/`; para analizar otro archivo, cópialo a esa carpeta.
2. Escribe el nombre del analista.
3. Pulsa *Ejecutar análisis*.
4. Si quieres guardar las operaciones evaluadas, pulsa *Guardar resultado*.

La página tiene cinco pestañas: Resumen, Alertas, Benford, Métricas y Bitácora. En la pestaña
Alertas se filtran las alertas por nivel y estado, se revisan las reglas que activó cada una y se
cambia su estado. Para cerrar la interfaz, vuelve a la terminal y presiona `Ctrl + C`.

### Pruebas

```bash
pytest
```

## Archivos que genera el sistema

Todo lo que el sistema produce se guarda en la carpeta `data/`, que se crea vacía y no se sube al
repositorio: la bitácora de auditoría, las alertas cerradas y, si se pulsa *Guardar resultado*, las
operaciones evaluadas. El detalle está en [ESTRUCTURA.md](ESTRUCTURA.md).

## Estructura

| Carpeta o archivo | Contenido |
|---|---|
| `main.py` | Abre la interfaz |
| `config/` | Reglas, pesos y umbrales (`reglas.json`) y columnas de los datos (`esquema.json`) |
| `data/` | Archivos que genera el sistema |
| `ejemplos/` | Archivo de operaciones para probar la carga de datos |
| `docs/` | Diagramas del sistema |
| `fraude/` | Código del sistema, organizado en paquetes |
| `tests/` | Pruebas con pytest |

La descripción de cada carpeta y archivo está en [ESTRUCTURA.md](ESTRUCTURA.md).

## Integrantes

- Medina Linares César Alexander
- Mendoza Becerra José David
- Valiente Cubas Evelyn Lorena
- Cieza Gamonal José Luis
