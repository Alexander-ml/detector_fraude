"""Detector de fraude en operaciones con tarjetas y transferencias.

Paquetes principales:
    datos      leer, guardar y validar las operaciones.
    variables  calcular las variables que usan las reglas.
    reglas     reglas de detección (patrón Strategy) y su fábrica (Factory Method).
    motor      aplicar las reglas y calcular el puntaje de riesgo.
    alertas    crear alertas y avisar a quien le interese (patrón Observer).
    auditoria  bitácora de auditoría y prueba de Benford.
    metricas   precisión, recall y F1.
    modelos    la alerta, sus detalles y sus estados.
    interfaz   aplicación Streamlit.
"""
