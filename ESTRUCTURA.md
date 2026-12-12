# Estructura del proyecto

Este documento describe qué hay en cada carpeta y archivo del proyecto y para qué sirve.
La instalación y el uso están en el [README](README.md).

```
detector_fraude/
├── main.py
├── requirements.txt
├── pytest.ini
├── config/
├── data/
├── ejemplos/
├── docs/
├── fraude/
└── tests/
```

## Recorrido de un análisis

Antes de ver cada carpeta, conviene conocer el orden en que el sistema trabaja. La interfaz
llama a la función `ejecutar` de `fraude/flujo.py`, que hace lo siguiente:

1. **Datos.** Lee el archivo de operaciones y lo valida contra `config/esquema.json`.
2. **Variables.** Calcula, por cliente y por tarjeta, las medidas que necesitan las reglas.
3. **Reglas.** Crea las reglas activas a partir de `config/reglas.json`.
4. **Motor.** Aplica las reglas a todas las operaciones, suma los puntos y asigna el nivel de riesgo.
5. **Alertas.** Crea una alerta por cada operación de nivel medio o alto y avisa a la bitácora,
   a la interfaz y a la exportación.
6. **Evaluación.** Calcula las métricas de detección y la prueba de Benford.

## Archivos de la carpeta principal

| Archivo | Para qué sirve |
|---|---|
| `main.py` | Abre la interfaz en el navegador (lanza `streamlit run fraude/interfaz/app.py`). |
| `requirements.txt` | Lista de librerías que necesita el proyecto: NumPy, Pandas, PyArrow, Streamlit y pytest. Se instalan con `pip install -r requirements.txt`. |
| `pytest.ini` | Le indica a pytest dónde están las pruebas (`tests/`) y desde qué carpeta importar el código. |
| `.gitignore` | Archivos que Git no debe subir: el entorno virtual, los archivos temporales de Python y el contenido de `data/`. |

## config/

Archivos de configuración en formato JSON. Permiten cambiar el comportamiento del sistema sin
modificar el código.

### reglas.json

Lista de las seis reglas de detección. Cada regla tiene estos campos:

| Campo | Qué indica | Ejemplo (R02) |
|---|---|---|
| `codigo` | Identificador de la regla | `"R02"` |
| `clase` | Clase de Python que la implementa | `"ReglaVelocidad"` |
| `nombre` | Nombre de la regla | `"Velocidad"` |
| `activa` | Si se aplica (`true`) o no (`false`) | `true` |
| `peso` | Puntos que suma cuando se cumple | `40` |
| `parametros` | Umbrales propios de la regla | `{"max_operaciones": 5, "ventana": "1h"}` |

Al final está la sección `niveles`, con el puntaje desde el que una operación es de riesgo medio
(40) y de riesgo alto (70).

Ejemplos de cambios que se hacen solo en este archivo:

- Desactivar una regla: cambiar `"activa": true` por `"activa": false`.
- Hacer más estricta la regla de velocidad: bajar `max_operaciones` de 5 a 4.
- Darle más importancia a una regla: subir su `peso`.

### esquema.json

Describe las 19 columnas que debe tener un archivo de operaciones. Para cada columna indica su
tipo de dato y si es obligatoria. La sección `valores_permitidos` fija los únicos valores válidos
de algunas columnas; por ejemplo, `canal` solo puede ser `pos`, `web`, `app`, `cajero` o `billetera`.

El validador usa este archivo para rechazar un archivo incompleto o con datos inválidos antes de
analizarlo.

| Grupo | Columnas |
|---|---|
| Identificación | `id_operacion`, `fecha_hora`, `id_cliente` |
| Tipo y canal | `tipo_operacion`, `canal`, `resultado` |
| Medios de pago | `id_tarjeta`, `id_cuenta_origen`, `id_beneficiario`, `id_dispositivo` |
| Comercio | `id_comercio`, `categoria_comercio` |
| Importe | `monto`, `moneda` |
| Ubicación | `ciudad`, `latitud`, `longitud` |
| Etiqueta de fraude | `es_fraude`, `tipo_fraude` |

Las columnas `es_fraude` y `tipo_fraude` indican si la operación es un fraude y de qué tipo. Solo
existen porque los datos son sintéticos; sirven para medir qué tan bien detecta el sistema.

## data/

Carpeta donde el sistema guarda lo que produce. Empieza vacía (solo tiene el archivo `.gitkeep`,
que existe para que Git conserve la carpeta) y su contenido no se sube al repositorio, porque
se vuelve a generar en cada ejecución.

| Archivo | Lo crea | Contenido |
|---|---|---|
| `bitacora.jsonl` | La interfaz | Bitácora de auditoría: un registro por línea con cada alerta creada y cada cambio de estado |
| `casos_cerrados.csv` | La interfaz | Alertas cerradas como falso positivo o fraude confirmado |
| `operaciones_evaluadas.parquet` | La interfaz (botón *Guardar resultado*) | Todas las operaciones con su puntaje, nivel y reglas cumplidas |

La bitácora no se borra entre ejecuciones: cada análisis agrega registros al final. Si se quiere
empezar de cero, basta con borrar los archivos de esta carpeta.

## ejemplos/

### operaciones_ejemplo.csv

Archivo de 3,132 operaciones con el mismo formato que describe `esquema.json`. Son datos sintéticos
(los datos reales de un banco son confidenciales), con 120 fraudes de seis tipos ya marcados en
`es_fraude` y `tipo_fraude`.

Es el archivo de entrada que la interfaz muestra por defecto. Para analizar otro archivo (CSV, JSON
o Parquet con el mismo formato), basta con copiarlo a esta carpeta.

Al analizarlo se obtienen 64 alertas, con una precisión de 0.98 y un recall de 0.53.

## docs/

Diagramas del sistema: arquitectura, clases y estados de una alerta.

## fraude/

Código del sistema. Cada subcarpeta es un paquete con una sola responsabilidad. Los archivos
`__init__.py` que aparecen en cada carpeta le indican a Python que esa carpeta es un paquete.

### flujo.py

Contiene la función `ejecutar`, que recorre todos los pasos del análisis (ver *Recorrido de un
análisis*) y devuelve un objeto `Resultado` con las operaciones evaluadas, el gestor de alertas,
la bitácora, el motor, las métricas y la prueba de Benford.

### excepciones.py

Errores propios del sistema. Todos heredan de `ErrorFraude`:

```
ErrorFraude
├── ErrorDatos                    problema al leer, validar o guardar datos
│   └── ColumnasFaltantesError    al archivo le faltan columnas obligatorias
├── ReglaDesconocidaError         reglas.json pide una regla que no existe
├── ConfiguracionInvalidaError    un archivo de configuración falta o está mal escrito
└── TransicionInvalidaError       cambio de estado de alerta no permitido
```

### datos/

| Archivo | Para qué sirve |
|---|---|
| `validador.py` | Comprueba los datos contra `esquema.json`: columnas obligatorias, valores vacíos, montos negativos y valores permitidos. Si algo falla, lanza un `ErrorDatos`. |
| `cargador.py` | Lee y guarda operaciones en CSV, JSON o Parquet según la extensión del archivo. Usa `try`, `except` y `finally` para convertir cualquier error de lectura o escritura en un `ErrorDatos`. |

### modelos/

Lo que comparten las alertas, la auditoría y la interfaz.

| Archivo | Clase | Qué representa |
|---|---|---|
| `alerta.py` | `Alerta`, `EstadoAlerta`, `DetalleRegla` | Una alerta, sus cinco estados posibles y el detalle de cada regla que la activó con sus puntos. |

Estados de una alerta:

```
nueva → en_revision → falso_positivo
                    → fraude_confirmado
                    → escalada → falso_positivo
                               → fraude_confirmado
```

Una alerta cerrada (falso positivo o fraude confirmado) ya no puede cambiar de estado.

### variables/

`calculo.py` agrega a las operaciones las columnas que necesitan las reglas, calculadas para toda
la tabla a la vez (sin recorrer fila por fila):

- Promedio y desviación de los montos anteriores de cada cliente, y qué tan lejos está el monto
  actual de ese promedio.
- Cantidad de operaciones de la misma tarjeta en una ventana de tiempo.
- Distancia y velocidad respecto de la operación anterior de la misma tarjeta (fórmula de haversine).
- Si el beneficiario o el dispositivo se usan por primera vez.

### reglas/

| Archivo | Contenido |
|---|---|
| `base.py` | Clase abstracta `Regla`. Toda regla tiene código, nombre, peso y parámetros, y un método `evaluar` que devuelve, para cada operación, si la regla se cumple. |
| `tarjetas.py` | R01 `ReglaMontoAtipico`, R02 `ReglaVelocidad`, R03 `ReglaViajeImposible` y R04 `ReglaPruebaTarjeta`. |
| `transferencias.py` | R05 `ReglaBeneficiarioNuevo` y R06 `ReglaDispositivoNuevo`. |
| `fabrica.py` | Clase `FabricaReglas` y el diccionario `REGISTRO`, que asocia cada nombre de clase de `reglas.json` con su clase. Crea las reglas activas a partir del archivo. |

Para agregar una regla nueva: se crea una clase hija de `Regla` con su método `evaluar`, se agrega
al `REGISTRO` de `fabrica.py` y se añade su configuración en `reglas.json`.

### motor/

| Archivo | Contenido |
|---|---|
| `motor_reglas.py` | Clase `MotorReglas`. Recibe las reglas, calcula las variables, evalúa cada regla sobre todas las operaciones y agrega las columnas de resultado: una por regla, el puntaje y el nivel. |
| `puntaje.py` | Funciones `calcular_puntaje` (suma los pesos de las reglas cumplidas, con tope de 100) y `clasificar_nivel` (bajo, medio o alto según `niveles` de `reglas.json`). |

### alertas/

| Archivo | Contenido |
|---|---|
| `gestor.py` | Clase `GestorAlertas`. Crea las alertas, controla que los cambios de estado sean permitidos y avisa a los observadores con `notificar`. |
| `observadores.py` | Clase abstracta `Observador` y sus tres hijas: `ObservadorBitacora` (escribe cada evento en la bitácora), `ObservadorInterfaz` (guarda los últimos eventos para mostrarlos en pantalla) y `ObservadorExportacion` (agrega al CSV de casos cerrados cada alerta que se cierra). |

### auditoria/

| Archivo | Contenido |
|---|---|
| `bitacora.py` | Clase `Bitacora`. Cada registro guarda quién hizo qué y cuándo, junto con el hash del registro anterior. Si alguien modifica o borra una línea, la cadena deja de coincidir y el método `verificar` lo detecta. |
| `benford.py` | Prueba de la ley de Benford sobre el primer dígito de los montos. Compara la distribución observada con la esperada y calcula el MAD y el chi-cuadrado. |

### metricas/

`evaluacion.py` compara lo que detectó el sistema con las etiquetas de fraude y calcula precisión,
recall y F1, en total, por tipo de fraude y para distintos umbrales de puntaje.

### interfaz/

`app.py` es la aplicación web hecha con Streamlit. Tiene una barra lateral para elegir el archivo de
`ejemplos/`, ejecutar el análisis y guardar el resultado, y cinco pestañas:

| Pestaña | Qué muestra |
|---|---|
| Resumen | Totales y operaciones por nivel de riesgo |
| Alertas | Lista de alertas con filtros por nivel y estado, detalle de reglas y cambio de estado |
| Benford | Distribución observada y esperada del primer dígito de los montos |
| Métricas | Precisión, recall y F1 con un umbral de puntaje ajustable, matriz de confusión y detección por tipo de fraude |
| Bitácora | Registros de la bitácora y verificación de su integridad |

## tests/

Pruebas unitarias con pytest. Se ejecutan con el comando `pytest`.

| Archivo | Prueba | Qué verifica |
|---|---|---|
| `test_reglas.py` | `test_beneficiario_nuevo_solo_marca_transferencias_con_monto_alto` | Una regla (R05) sobre una tabla de 4 filas con resultado conocido |
| `test_motor.py` | `test_puntaje_suma_los_pesos_y_no_pasa_de_100` | El puntaje suma los pesos de las reglas cumplidas y se recorta en 100 |
| `test_alertas.py` | `test_alerta_sigue_el_flujo_de_estados_y_avisa_a_sus_observadores` | Una alerta recorre sus estados, avisa a la bitácora y al exportador, y no deja reabrir un caso cerrado |
| `test_auditoria.py` | `test_bitacora_detecta_un_registro_modificado` | La cadena de hashes detecta que alguien editó un registro |
| `test_flujo.py` | `test_flujo_completo_detecta_fraude_con_buena_precision` | Todo el sistema junto: datos, reglas, alertas y bitácora, con precisión mayor a 0.8 |